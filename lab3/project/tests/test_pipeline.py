"""Test integracyjny całego przebiegu end-to-end (Etap 4)."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def test_full_pipeline_end_to_end_from_clean_directories(tmp_path: Path) -> None:
    """Sprawdza czyste uruchomienie całego przebiegu od zera i kompletność artefaktów oraz wyników."""
    artifacts_dir = tmp_path / "artifacts"
    outputs_dir = tmp_path / "outputs"

    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.run_pipeline",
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
    assert "Integralność danych: OK" in proc.stdout

    # Weryfikacja zapisanych artefaktów
    assert (artifacts_dir / "vectorizer.joblib").is_file()
    assert (artifacts_dir / "model.joblib").is_file()
    assert (artifacts_dir / "metadata.json").is_file()

    # Weryfikacja wyników walidacji
    predictions_file = outputs_dir / "validation_predictions.csv"
    metrics_file = outputs_dir / "metrics.json"
    assert predictions_file.is_file()
    assert metrics_file.is_file()

    with predictions_file.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 60

    metrics = json.loads(metrics_file.read_text(encoding="utf-8"))
    cm = metrics["confusion_matrix"]
    assert cm["tp"] + cm["tn"] + cm["fp"] + cm["fn"] == 60
