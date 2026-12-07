"""Testy weryfikujące skrypt eksperymentalny z Etapu 5."""

from __future__ import annotations

import json
from pathlib import Path

from src.data import verify_data_checksums
from src.experiments import run_experiments

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def test_run_experiments_covers_all_four_unknowns_without_touching_data(
    tmp_path: Path,
) -> None:
    """Sprawdza kompletność raportu 4 niewiadomych oraz brak modyfikacji danych źródłowych."""
    output_file = tmp_path / "experiments.json"
    report = run_experiments(data_dir=DATA_DIR, output_path=output_file)

    assert output_file.is_file()
    saved = json.loads(output_file.read_text(encoding="utf-8"))
    assert set(saved.keys()) == {
        "unknown_1_feature_noise_and_min_df",
        "unknown_2_lowercasing_vs_case_sensitive_char_ngrams",
        "unknown_3_decision_threshold_sweep",
        "unknown_4_shared_threads_and_top_features",
    }

    # Suma próbek w podziale na wspólne wątki i resztę musi wynosić 60
    u4 = report["unknown_4_shared_threads_and_top_features"]
    in_shared = u4["validation_in_shared_threads"]["total_samples"]
    outside_shared = u4["validation_outside_shared_threads"]["total_samples"]
    assert in_shared + outside_shared == 60
    assert len(u4["baseline_top_features"]["top_spam_features"]) == 10
    assert len(u4["baseline_top_features"]["top_ham_features"]) == 10

    # Dane źródłowe nadal nienaruszone
    assert verify_data_checksums(DATA_DIR) == {"train.csv": True, "validation.csv": True}
