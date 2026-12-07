"""Testy predykcji z zapisanego modelu, odtwarzalności bez uczenia i obliczania miar (Etap 3)."""

from __future__ import annotations

import csv
import json
import math
import subprocess
import sys
from pathlib import Path

from src.data import load_dataset
from src.evaluate import compute_metrics
from src.model import (
    ModelConfig,
    apply_threshold,
    predict_spam_proba,
    save_artifacts,
    train_spam_classifier,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def test_compute_metrics_matches_hand_calculated_asymmetric_case() -> None:
    """Sprawdza poprawność TP, TN, FP, FN oraz Precision, Recall i F1 na ręcznym przykładzie."""
    # TP=3, FN=2, FP=1, TN=4 -> Precision=3/4=0.75, Recall=3/5=0.6, F1=2*0.75*0.6/1.35=2/3
    true_labels = ["spam"] * 5 + ["ham"] * 5
    predicted_labels = [
        "spam", "spam", "spam", "ham", "ham",  # 3 TP, 2 FN
        "spam", "ham", "ham", "ham", "ham",    # 1 FP, 4 TN
    ]

    metrics = compute_metrics(true_labels, predicted_labels)
    assert metrics["total_samples"] == 10
    assert metrics["confusion_matrix"] == {"tp": 3, "tn": 4, "fp": 1, "fn": 2}
    assert math.isclose(metrics["precision"], 0.75, rel_tol=1e-12)
    assert math.isclose(metrics["recall"], 0.60, rel_tol=1e-12)
    assert math.isclose(metrics["f1"], 2.0 / 3.0, rel_tol=1e-12)


def test_reloaded_model_predicts_identically_in_separate_process_without_retraining(
    tmp_path: Path,
) -> None:
    """Sprawdza, że osobny proces wczytujący zapisane artefakty daje identyczne wyniki jak model w pamięci."""
    train_split = load_dataset(DATA_DIR / "train.csv")
    val_split = load_dataset(DATA_DIR / "validation.csv")

    config = ModelConfig(threshold=0.5)
    vectorizer, classifier, metadata = train_spam_classifier(
        train_split.texts,
        train_split.labels,
        config=config,
    )
    expected_probs = predict_spam_proba(vectorizer, classifier, val_split.texts)
    expected_labels = apply_threshold(expected_probs, threshold=0.5)

    artifacts_dir = tmp_path / "artifacts"
    outputs_dir = tmp_path / "outputs"
    save_artifacts(vectorizer, classifier, metadata, artifacts_dir=artifacts_dir)

    # Osobny proces Pythona — brak dostępu do obiektów w pamięci, wyłącznie odczyt artefaktów
    eval_proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.evaluate",
            "--data-dir",
            str(DATA_DIR),
            "--artifacts-dir",
            str(artifacts_dir),
            "--outputs-dir",
            str(outputs_dir),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Macierz pomyłek:" in eval_proc.stdout

    predictions_file = outputs_dir / "validation_predictions.csv"
    metrics_file = outputs_dir / "metrics.json"
    assert predictions_file.is_file()
    assert metrics_file.is_file()

    with predictions_file.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 60
    assert [row["message_id"] for row in rows] == val_split.message_ids
    for row, exp_prob, exp_label in zip(rows, expected_probs, expected_labels):
        assert math.isclose(float(row["spam_probability"]), exp_prob, rel_tol=1e-9, abs_tol=1e-9)
        assert row["predicted_label"] == exp_label

    metrics = json.loads(metrics_file.read_text(encoding="utf-8"))
    cm = metrics["confusion_matrix"]
    assert cm["tp"] + cm["tn"] + cm["fp"] + cm["fn"] == 60
    assert 0.0 <= metrics["precision"] <= 1.0
    assert 0.0 <= metrics["recall"] <= 1.0
    assert 0.0 <= metrics["f1"] <= 1.0

    # Klasyfikacja zupełnie nowej wiadomości spoza CSV w osobnym procesie
    pred_proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.predict",
            "--artifacts-dir",
            str(artifacts_dir),
            "--text",
            "FREE cash offer!!! Claim your prize today!!!",
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    single_pred = json.loads(pred_proc.stdout)
    assert 0.0 <= single_pred["spam_probability"] <= 1.0
    assert single_pred["predicted_label"] in {"ham", "spam"}
    assert single_pred["threshold"] == 0.5
