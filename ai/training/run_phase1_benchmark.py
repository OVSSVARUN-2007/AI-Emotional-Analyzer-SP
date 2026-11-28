"""Run Phase 1 baselines, ablation studies, and temperature-scaling calibration benchmark.

Strictly prevents data leakage:
  - TF-IDF, StandardScaler, and topic MultiLabelBinarizer are fit on train split only.
  - Hyperparameters, early-stopping checkpoints, and temperature T* are fit on validation only.
  - Held-out test split is evaluated once per model.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MultiLabelBinarizer, StandardScaler
from torch.utils.data import DataLoader, TensorDataset

AI_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = AI_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ai.nlp.fusion import (  # noqa: E402
    DualBranchFusionClassifier,
    compute_calibration_metrics,
    evaluate_logits_with_calibration,
)
from ai.nlp.text import normalize_text  # noqa: E402

RANDOM_STATE = 42


def set_seed(seed: int = RANDOM_STATE) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def make_stratified_splits(
    df: pd.DataFrame, seed: int = RANDOM_STATE
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Create a deterministic 60/20/20 split stratified jointly by sentiment and emotion."""
    work = df.copy()
    work["clean_text"] = work["feedback_text"].map(normalize_text)
    work["sentiment"] = work["sentiment"].astype(str).str.strip().str.lower()
    work["emotion"] = work["emotion"].astype(str).str.strip().str.lower()
    work["topic_list"] = work["topics"].fillna("").apply(
        lambda s: [item.strip() for item in str(s).split(",") if item.strip()]
    )
    work["strat_key"] = work.apply(
        lambda r: "mixed" if r["sentiment"] == "mixed" else f"{r['sentiment']}__{r['emotion']}",
        axis=1,
    )

    train_df, holdout_df = train_test_split(
        work, test_size=0.40, random_state=seed, stratify=work["strat_key"]
    )
    val_df, test_df = train_test_split(
        holdout_df, test_size=0.50, random_state=seed, stratify=holdout_df["strat_key"]
    )
    return train_df.reset_index(drop=True), val_df.reset_index(drop=True), test_df.reset_index(drop=True)


@torch.no_grad()
def encode_distilbert_embeddings(
    texts: list[str],
    tokenizer: Any,
    model: Any,
    max_length: int = 64,
    batch_size: int = 64,
) -> np.ndarray:
    """Extract mean-pooled 768-d DistilBERT representations without cross-sample leakage."""
    model.eval()
    chunks: list[np.ndarray] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        enc = tokenizer(batch, padding=True, truncation=True, max_length=max_length, return_tensors="pt")
        hidden = model(**enc).last_hidden_state
        mask = enc["attention_mask"].unsqueeze(-1).float()
        pooled = (hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1e-9)
        chunks.append(pooled.cpu().numpy())
    return np.vstack(chunks).astype(np.float32)


def run_tfidf_logreg_baseline(
    train_texts: list[str],
    val_texts: list[str],
    test_texts: list[str],
    train_y: np.ndarray,
    val_y: np.ndarray,
    test_y: np.ndarray,
    labels: list[str],
    seed: int = RANDOM_STATE,
) -> dict[str, Any]:
    """Fit TF-IDF on train only, tune C/ngrams on validation Macro-F1, evaluate once on test."""
    best_f1 = -1.0
    best_cfg: dict[str, Any] = {}
    best_vec = None
    best_clf = None

    for ngram in [(1, 1), (1, 2)]:
        vec = TfidfVectorizer(
            sublinear_tf=True,
            strip_accents="unicode",
            ngram_range=ngram,
            max_features=5000,
            min_df=1,
        )
        x_tr = vec.fit_transform(train_texts)
        x_va = vec.transform(val_texts)
        for c_val in [0.1, 0.5, 1.0, 2.0, 5.0, 10.0]:
            clf = LogisticRegression(C=c_val, max_iter=2000, class_weight="balanced", random_state=seed)
            clf.fit(x_tr, train_y)
            f1 = float(f1_score(val_y, clf.predict(x_va), average="macro", zero_division=0))
            if f1 > best_f1:
                best_f1 = f1
                best_cfg = {"ngram_range": list(ngram), "C": c_val}
                best_vec = vec
                best_clf = clf

    assert best_vec is not None and best_clf is not None
    val_logits = best_clf.decision_function(best_vec.transform(val_texts))
    test_logits = best_clf.decision_function(best_vec.transform(test_texts))
    if val_logits.ndim == 1:
        val_logits = np.column_stack([-val_logits, val_logits])
        test_logits = np.column_stack([-test_logits, test_logits])

    result = evaluate_logits_with_calibration(val_logits, val_y, test_logits, test_y, labels)
    result["best_params"] = best_cfg
    result["best_val_macro_f1"] = round(best_f1, 4)
    return result


def train_and_eval_fusion_model(
    mode: str,
    x_bert_tr: np.ndarray,
    x_tfidf_tr: np.ndarray,
    y_sent_tr: np.ndarray,
    y_emo_tr: np.ndarray,
    y_top_tr: np.ndarray,
    x_bert_va: np.ndarray,
    x_tfidf_va: np.ndarray,
    y_sent_va: np.ndarray,
    y_emo_va: np.ndarray,
    x_bert_te: np.ndarray,
    x_tfidf_te: np.ndarray,
    y_sent_te: np.ndarray,
    y_emo_te: np.ndarray,
    sent_labels: list[str],
    emo_labels: list[str],
    single_task_target: str = "sentiment",
    epochs: int = 35,
    batch_size: int = 32,
    lr: float = 5e-4,
    seed: int = RANDOM_STATE,
) -> dict[str, Any]:
    """Train a fusion/ablation classifier on train only and select best checkpoint by val Macro-F1."""
    set_seed(seed)
    ds_tr = TensorDataset(
        torch.tensor(x_bert_tr, dtype=torch.float32),
        torch.tensor(x_tfidf_tr, dtype=torch.float32),
        torch.tensor(y_sent_tr, dtype=torch.long),
        torch.tensor(y_emo_tr, dtype=torch.long),
        torch.tensor(y_top_tr, dtype=torch.float32),
    )
    loader_tr = DataLoader(ds_tr, batch_size=batch_size, shuffle=True)

    model = DualBranchFusionClassifier(
        mode=mode,
        bert_dim=x_bert_tr.shape[1],
        tfidf_dim=x_tfidf_tr.shape[1],
        num_sent=len(sent_labels),
        num_emo=len(emo_labels),
        num_topics=y_top_tr.shape[1],
        single_task_target=single_task_target,
    )
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    ce_sent = nn.CrossEntropyLoss()
    ce_emo = nn.CrossEntropyLoss()
    bce_top = nn.BCEWithLogitsLoss()

    va_bert_t = torch.tensor(x_bert_va, dtype=torch.float32)
    va_tfidf_t = torch.tensor(x_tfidf_va, dtype=torch.float32)
    te_bert_t = torch.tensor(x_bert_te, dtype=torch.float32)
    te_tfidf_t = torch.tensor(x_tfidf_te, dtype=torch.float32)

    best_val_score = -1.0
    best_val_nll = float("inf")
    best_state = None
    best_epoch = 0

    for epoch in range(1, epochs + 1):
        model.train()
        for b_bert, b_tfidf, b_ys, b_ye, b_yt in loader_tr:
            optimizer.zero_grad()
            outs = model(b_bert, b_tfidf)
            if model.is_multitask:
                loss = ce_sent(outs["sentiment"], b_ys) + ce_emo(outs["emotion"], b_ye)
                if "topics" in outs and b_yt.shape[1] > 0:
                    loss = loss + 0.5 * bce_top(outs["topics"], b_yt)
            elif single_task_target == "sentiment":
                loss = ce_sent(outs["sentiment"], b_ys)
            else:
                loss = ce_emo(outs["emotion"], b_ye)
            loss.backward()
            optimizer.step()

        model.eval()
        with torch.no_grad():
            va_outs = model(va_bert_t, va_tfidf_t)
        if model.is_multitask:
            f1_s = f1_score(y_sent_va, np.argmax(va_outs["sentiment"].numpy(), axis=1), average="macro", zero_division=0)
            f1_e = f1_score(y_emo_va, np.argmax(va_outs["emotion"].numpy(), axis=1), average="macro", zero_division=0)
            val_score = 0.5 * (f1_s + f1_e)
            val_nll = (
                compute_calibration_metrics(va_outs["sentiment"].numpy(), y_sent_va)["nll"]
                + compute_calibration_metrics(va_outs["emotion"].numpy(), y_emo_va)["nll"]
            )
        elif single_task_target == "sentiment":
            val_score = f1_score(y_sent_va, np.argmax(va_outs["sentiment"].numpy(), axis=1), average="macro", zero_division=0)
            val_nll = compute_calibration_metrics(va_outs["sentiment"].numpy(), y_sent_va)["nll"]
        else:
            val_score = f1_score(y_emo_va, np.argmax(va_outs["emotion"].numpy(), axis=1), average="macro", zero_division=0)
            val_nll = compute_calibration_metrics(va_outs["emotion"].numpy(), y_emo_va)["nll"]

        if (val_score > best_val_score + 1e-4) or (abs(val_score - best_val_score) <= 1e-4 and val_nll < best_val_nll):
            best_val_score = float(val_score)
            best_val_nll = float(val_nll)
            best_epoch = epoch
            best_state = {k: v.clone() for k, v in model.state_dict().items()}

    assert best_state is not None
    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        va_outs = model(va_bert_t, va_tfidf_t)
        te_outs = model(te_bert_t, te_tfidf_t)

    result: dict[str, Any] = {"best_epoch": best_epoch, "best_val_macro_f1": round(best_val_score, 4)}
    if "sentiment" in te_outs:
        result["sentiment"] = evaluate_logits_with_calibration(
            va_outs["sentiment"].numpy(), y_sent_va, te_outs["sentiment"].numpy(), y_sent_te, sent_labels
        )
    if "emotion" in te_outs:
        result["emotion"] = evaluate_logits_with_calibration(
            va_outs["emotion"].numpy(), y_emo_va, te_outs["emotion"].numpy(), y_emo_te, emo_labels
        )
    return result


def run_benchmark(
    dataset_path: Path,
    output_path: Path,
    bert_model_name: str = "distilbert-base-uncased-finetuned-sst-2-english",
    local_files_only: bool = False,
) -> dict[str, Any]:
    """Execute the full Phase 1 baseline, ablation, and calibration evaluation suite."""
    from transformers import AutoModel, AutoTokenizer

    t0 = time.time()
    set_seed(RANDOM_STATE)
    df = pd.read_csv(dataset_path)
    train_df, val_df, test_df = make_stratified_splits(df, seed=RANDOM_STATE)

    sent_labels = sorted(train_df["sentiment"].unique().tolist())
    emo_labels = sorted(train_df["emotion"].unique().tolist())
    sent_to_id = {label: idx for idx, label in enumerate(sent_labels)}
    emo_to_id = {label: idx for idx, label in enumerate(emo_labels)}

    mlb = MultiLabelBinarizer()
    y_top_tr = mlb.fit_transform(train_df["topic_list"])

    tfidf_vec = TfidfVectorizer(
        sublinear_tf=True,
        strip_accents="unicode",
        ngram_range=(1, 2),
        max_features=5000,
        min_df=1,
    )
    x_tfidf_tr = tfidf_vec.fit_transform(train_df["clean_text"].tolist()).toarray().astype(np.float32)
    x_tfidf_va = tfidf_vec.transform(val_df["clean_text"].tolist()).toarray().astype(np.float32)
    x_tfidf_te = tfidf_vec.transform(test_df["clean_text"].tolist()).toarray().astype(np.float32)

    tokenizer = AutoTokenizer.from_pretrained(bert_model_name, local_files_only=local_files_only)
    bert_model = AutoModel.from_pretrained(bert_model_name, local_files_only=local_files_only)

    x_bert_tr_raw = encode_distilbert_embeddings(train_df["clean_text"].tolist(), tokenizer, bert_model)
    x_bert_va_raw = encode_distilbert_embeddings(val_df["clean_text"].tolist(), tokenizer, bert_model)
    x_bert_te_raw = encode_distilbert_embeddings(test_df["clean_text"].tolist(), tokenizer, bert_model)

    scaler = StandardScaler()
    x_bert_tr = scaler.fit_transform(x_bert_tr_raw).astype(np.float32)
    x_bert_va = scaler.transform(x_bert_va_raw).astype(np.float32)
    x_bert_te = scaler.transform(x_bert_te_raw).astype(np.float32)

    y_sent_tr = train_df["sentiment"].map(sent_to_id).to_numpy()
    y_sent_va = val_df["sentiment"].map(sent_to_id).to_numpy()
    y_sent_te = test_df["sentiment"].map(sent_to_id).to_numpy()

    y_emo_tr = train_df["emotion"].map(emo_to_id).to_numpy()
    y_emo_va = val_df["emotion"].map(emo_to_id).to_numpy()
    y_emo_te = test_df["emotion"].map(emo_to_id).to_numpy()

    shared_args = (
        x_bert_tr, x_tfidf_tr, y_sent_tr, y_emo_tr, y_top_tr,
        x_bert_va, x_tfidf_va, y_sent_va, y_emo_va,
        x_bert_te, x_tfidf_te, y_sent_te, y_emo_te,
        sent_labels, emo_labels,
    )

    models: dict[str, Any] = {
        "tfidf_logreg_sentiment": run_tfidf_logreg_baseline(
            train_df["clean_text"].tolist(),
            val_df["clean_text"].tolist(),
            test_df["clean_text"].tolist(),
            y_sent_tr, y_sent_va, y_sent_te, sent_labels,
        ),
        "tfidf_logreg_emotion": run_tfidf_logreg_baseline(
            train_df["clean_text"].tolist(),
            val_df["clean_text"].tolist(),
            test_df["clean_text"].tolist(),
            y_emo_tr, y_emo_va, y_emo_te, emo_labels,
        ),
        "distilbert_single_sentiment": train_and_eval_fusion_model(
            "distilbert_single", *shared_args, single_task_target="sentiment"
        ),
        "distilbert_single_emotion": train_and_eval_fusion_model(
            "distilbert_single", *shared_args, single_task_target="emotion"
        ),
        "gated_single_sentiment": train_and_eval_fusion_model(
            "gated_single", *shared_args, single_task_target="sentiment"
        ),
        "gated_single_emotion": train_and_eval_fusion_model(
            "gated_single", *shared_args, single_task_target="emotion"
        ),
        "full_gated_multitask": train_and_eval_fusion_model("full_multitask", *shared_args),
        "ablation_no_tfidf_multitask": train_and_eval_fusion_model("no_tfidf_multitask", *shared_args),
        "ablation_no_gate_multitask": train_and_eval_fusion_model("no_gate_multitask", *shared_args),
    }

    report = {
        "runtime_seconds": round(time.time() - t0, 2),
        "dataset": str(dataset_path.relative_to(PROJECT_ROOT)),
        "bert_backbone": bert_model_name,
        "random_state": RANDOM_STATE,
        "split_sizes": {"train": len(train_df), "validation": len(val_df), "test": len(test_df)},
        "tfidf_vocab_dim": int(x_tfidf_tr.shape[1]),
        "sent_labels": sent_labels,
        "emo_labels": emo_labels,
        "topic_labels": mlb.classes_.tolist(),
        "models": models,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset",
        type=Path,
        default=AI_DIR / "datasets" / "real_labeled_feedback_test.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=AI_DIR / "models" / "phase1_experiment_metrics.json",
    )
    parser.add_argument(
        "--bert-model",
        default="distilbert-base-uncased-finetuned-sst-2-english",
    )
    parser.add_argument("--local-files-only", action="store_true")
    args = parser.parse_args()

    report = run_benchmark(
        dataset_path=args.dataset,
        output_path=args.output,
        bert_model_name=args.bert_model,
        local_files_only=args.local_files_only,
    )
    print(f"Saved Phase 1 experimental metrics to {args.output} ({report['runtime_seconds']}s)")


if __name__ == "__main__":
    main()
