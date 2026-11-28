"""Unit tests for experimental dual-branch fusion, stratified splits, and calibration."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

torch = pytest.importorskip("torch")

from ai.nlp.fusion import (  # noqa: E402
    VALID_FUSION_MODES,
    DualBranchFusionClassifier,
    compute_calibration_metrics,
    fit_temperature,
)
from ai.training.run_phase1_benchmark import make_stratified_splits  # noqa: E402


def test_fusion_modes_forward_shapes() -> None:
    bert_emb = torch.randn(4, 768)
    tfidf_vec = torch.randn(4, 120)

    for mode in VALID_FUSION_MODES:
        model = DualBranchFusionClassifier(
            mode=mode,
            bert_dim=768,
            tfidf_dim=120,
            num_sent=4,
            num_emo=7,
            num_topics=5,
            single_task_target="sentiment",
        )
        out = model(bert_emb, tfidf_vec)
        if "multitask" in mode:
            assert set(out.keys()) == {"sentiment", "emotion", "topics"}
            assert out["sentiment"].shape == (4, 4)
            assert out["emotion"].shape == (4, 7)
            assert out["topics"].shape == (4, 5)
        else:
            assert set(out.keys()) == {"sentiment"}
            assert out["sentiment"].shape == (4, 4)


def test_temperature_scaling_improves_overconfident_nll() -> None:
    rng = np.random.default_rng(42)
    y = np.array([0, 1, 2, 0, 1, 2, 0, 1, 2, 0] * 4)
    logits = np.full((len(y), 3), -4.0)
    for i, cls in enumerate(y):
        if i % 4 != 0:
            logits[i, cls] = 8.0
        else:
            logits[i, (cls + 1) % 3] = 6.0  # overconfident mistake
    logits += rng.normal(0, 0.2, size=logits.shape)

    before = compute_calibration_metrics(logits, y, temperature=1.0)
    t_opt = fit_temperature(logits, y)
    after = compute_calibration_metrics(logits, y, temperature=t_opt)

    assert t_opt > 1.0
    assert after["nll"] < before["nll"]
    assert after["brier"] < before["brier"]


def test_make_stratified_splits_disjoint_and_covers_labels() -> None:
    df = pd.read_csv(PROJECT_ROOT / "ai" / "datasets" / "real_labeled_feedback_test.csv")
    tr, va, te = make_stratified_splits(df, seed=42)

    assert len(tr) + len(va) + len(te) == len(df)
    assert set(tr["feedback_id"]).isdisjoint(set(va["feedback_id"]))
    assert set(tr["feedback_id"]).isdisjoint(set(te["feedback_id"]))
    assert set(va["feedback_id"]).isdisjoint(set(te["feedback_id"]))

    assert set(tr["sentiment"]) == set(va["sentiment"]) == set(te["sentiment"])
    assert set(tr["emotion"]) == set(va["emotion"]) == set(te["emotion"])
