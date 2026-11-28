"""Experimental dual-branch TF-IDF + DistilBERT gated fusion and calibration utilities."""

from __future__ import annotations

from typing import Any

import numpy as np
import torch
import torch.nn as nn
from scipy.optimize import minimize_scalar
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

VALID_FUSION_MODES = (
    "distilbert_single",
    "gated_single",
    "full_multitask",
    "no_tfidf_multitask",
    "no_gate_multitask",
)


def softmax_with_temperature(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    """Compute numerically stable softmax probabilities scaled by temperature T > 0."""
    scaled = logits / max(float(temperature), 1e-6)
    scaled = scaled - np.max(scaled, axis=1, keepdims=True)
    exp_l = np.exp(scaled)
    return exp_l / np.sum(exp_l, axis=1, keepdims=True)


def compute_calibration_metrics(
    logits: np.ndarray,
    y_true: np.ndarray,
    temperature: float = 1.0,
    n_bins: int = 10,
) -> dict[str, float]:
    """Compute ECE (equal-width bins), multi-class Brier score, and NLL."""
    probs = softmax_with_temperature(logits, temperature=temperature)
    n = len(y_true)
    n_classes = probs.shape[1]

    p_true = np.clip(probs[np.arange(n), y_true], 1e-12, 1.0)
    nll = float(-np.mean(np.log(p_true)))

    one_hot = np.eye(n_classes)[y_true]
    brier = float(np.mean(np.sum((probs - one_hot) ** 2, axis=1)))

    confidences = np.max(probs, axis=1)
    predictions = np.argmax(probs, axis=1)
    accuracies = (predictions == y_true).astype(float)

    bin_edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        lo, hi = bin_edges[i], bin_edges[i + 1]
        if i == 0:
            mask = (confidences >= lo) & (confidences <= hi)
        else:
            mask = (confidences > lo) & (confidences <= hi)
        if np.any(mask):
            bin_acc = float(np.mean(accuracies[mask]))
            bin_conf = float(np.mean(confidences[mask]))
            ece += (np.sum(mask) / n) * abs(bin_acc - bin_conf)

    return {
        "ece": round(float(ece), 6),
        "brier": round(float(brier), 6),
        "nll": round(float(nll), 6),
    }


def fit_temperature(val_logits: np.ndarray, val_y: np.ndarray) -> float:
    """Optimize scalar temperature T > 0 on validation logits by minimizing NLL."""

    def _val_nll(temp: float) -> float:
        return compute_calibration_metrics(val_logits, val_y, temperature=temp)["nll"]

    res = minimize_scalar(_val_nll, bounds=(0.1, 10.0), method="bounded")
    return float(res.x)


def compute_classification_metrics(
    y_true: np.ndarray, y_pred: np.ndarray, labels: list[str]
) -> dict[str, Any]:
    """Compute accuracy, macro precision/recall/F1, and confusion matrix."""
    acc = float(accuracy_score(y_true, y_pred))
    prec, rec, f1, _ = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=list(range(len(labels))),
        average="macro",
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(labels))))
    return {
        "accuracy": round(acc, 4),
        "macro_precision": round(float(prec), 4),
        "macro_recall": round(float(rec), 4),
        "macro_f1": round(float(f1), 4),
        "labels": labels,
        "confusion_matrix": cm.tolist(),
    }


def evaluate_logits_with_calibration(
    val_logits: np.ndarray,
    val_y: np.ndarray,
    test_logits: np.ndarray,
    test_y: np.ndarray,
    labels: list[str],
) -> dict[str, Any]:
    """Evaluate classification metrics and before/after temperature scaling on test logits."""
    preds = np.argmax(test_logits, axis=1)
    cls_metrics = compute_classification_metrics(test_y, preds, labels)

    cal_before = compute_calibration_metrics(test_logits, test_y, temperature=1.0)
    opt_temp = fit_temperature(val_logits, val_y)
    cal_after = compute_calibration_metrics(test_logits, test_y, temperature=opt_temp)

    return {
        "classification": cls_metrics,
        "calibration": {
            "optimal_temperature": round(opt_temp, 4),
            "before_temp_scaling": cal_before,
            "after_temp_scaling": cal_after,
            "delta_ece": round(cal_after["ece"] - cal_before["ece"], 6),
            "delta_brier": round(cal_after["brier"] - cal_before["brier"], 6),
            "delta_nll": round(cal_after["nll"] - cal_before["nll"], 6),
        },
    }


class DualBranchFusionClassifier(nn.Module):
    """Configurable TF-IDF + DistilBERT gated/concat fusion classifier for ablation studies."""

    def __init__(
        self,
        mode: str,
        bert_dim: int,
        tfidf_dim: int,
        num_sent: int,
        num_emo: int,
        num_topics: int = 0,
        single_task_target: str = "sentiment",
        branch_dim: int = 256,
        fused_dim: int = 512,
    ) -> None:
        super().__init__()
        if mode not in VALID_FUSION_MODES:
            raise ValueError(f"mode must be one of {VALID_FUSION_MODES}, got {mode!r}")
        if single_task_target not in ("sentiment", "emotion"):
            raise ValueError("single_task_target must be 'sentiment' or 'emotion'")

        self.mode = mode
        self.single_task_target = single_task_target
        self.use_tfidf = mode in ("gated_single", "full_multitask", "no_gate_multitask")
        self.use_gate = mode in ("gated_single", "full_multitask")
        self.is_multitask = mode in ("full_multitask", "no_tfidf_multitask", "no_gate_multitask")

        if self.use_tfidf:
            self.tfidf_proj = nn.Sequential(
                nn.Linear(tfidf_dim, branch_dim),
                nn.LayerNorm(branch_dim),
                nn.ReLU(),
                nn.Dropout(0.3),
            )
            self.bert_proj = nn.Sequential(
                nn.Linear(bert_dim, branch_dim),
                nn.LayerNorm(branch_dim),
                nn.ReLU(),
                nn.Dropout(0.3),
            )
            if self.use_gate:
                self.gate = nn.Sequential(
                    nn.Linear(branch_dim * 2, branch_dim),
                    nn.Sigmoid(),
                )
                self.fusion_mlp = nn.Sequential(
                    nn.LayerNorm(branch_dim),
                    nn.Linear(branch_dim, fused_dim),
                    nn.ReLU(),
                    nn.Dropout(0.2),
                )
            else:
                self.fusion_mlp = nn.Sequential(
                    nn.Linear(branch_dim * 2, fused_dim),
                    nn.LayerNorm(fused_dim),
                    nn.ReLU(),
                    nn.Dropout(0.2),
                )
        else:
            self.bert_head_proj = nn.Sequential(
                nn.Linear(bert_dim, fused_dim),
                nn.LayerNorm(fused_dim),
                nn.ReLU(),
                nn.Dropout(0.2),
            )

        if self.is_multitask:
            self.head_sent = nn.Linear(fused_dim, num_sent)
            self.head_emo = nn.Linear(fused_dim, num_emo)
            self.head_topics = nn.Linear(fused_dim, num_topics) if num_topics > 0 else None
        else:
            out_dim = num_sent if single_task_target == "sentiment" else num_emo
            self.head_single = nn.Linear(fused_dim, out_dim)

    def forward(self, bert_emb: torch.Tensor, tfidf: torch.Tensor) -> dict[str, torch.Tensor]:
        if self.use_tfidf:
            h_tfidf = self.tfidf_proj(tfidf)
            h_bert = self.bert_proj(bert_emb)
            if self.use_gate:
                gate_w = self.gate(torch.cat([h_tfidf, h_bert], dim=-1))
                fused = gate_w * h_bert + (1.0 - gate_w) * h_tfidf
                rep = self.fusion_mlp(fused)
            else:
                rep = self.fusion_mlp(torch.cat([h_tfidf, h_bert], dim=-1))
        else:
            rep = self.bert_head_proj(bert_emb)

        if self.is_multitask:
            outputs = {"sentiment": self.head_sent(rep), "emotion": self.head_emo(rep)}
            if self.head_topics is not None:
                outputs["topics"] = self.head_topics(rep)
            return outputs
        return {self.single_task_target: self.head_single(rep)}
