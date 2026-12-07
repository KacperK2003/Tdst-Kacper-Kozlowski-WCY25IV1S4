"""Pełny przebieg prototypu rozpoznawania spamu (Kroki 1-5 planu z Labu 2)."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from src.data import verify_data_checksums
from src.evaluate import run_evaluation
from src.model import DEFAULT_THRESHOLD
from src.train import run_training


def run_full_pipeline(
    data_dir: Path | str = Path("data"),
    artifacts_dir: Path | str = Path("artifacts"),
    outputs_dir: Path | str = Path("outputs"),
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, Any]:
    """Uruchamia cały przebieg: weryfikację danych, uczenie, zapis artefaktów, predykcję i ocenę."""
    checksums = verify_data_checksums(data_dir)
    if not all(checksums.values()):
        raise RuntimeError(
            f"Niezgodne sumy kontrolne danych wejściowych w {data_dir}: {checksums}"
        )

    training_result = run_training(
        data_dir=data_dir,
        artifacts_dir=artifacts_dir,
        threshold=threshold,
    )
    evaluation_result = run_evaluation(
        data_dir=data_dir,
        artifacts_dir=artifacts_dir,
        outputs_dir=outputs_dir,
        threshold=None,  # próg pobierany z zapisanego artifacts/metadata.json
    )
    return {
        "checksums": checksums,
        "training": training_result,
        "evaluation": evaluation_result,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Uruchomienie całego przebiegu: przygotowanie, uczenie, predykcja i ocena."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data"),
        help="Katalog z danymi wejściowymi (domyślnie: data).",
    )
    parser.add_argument(
        "--artifacts-dir",
        type=Path,
        default=Path("artifacts"),
        help="Katalog docelowy na zapisane artefakty modelu (domyślnie: artifacts).",
    )
    parser.add_argument(
        "--outputs-dir",
        type=Path,
        default=Path("outputs"),
        help="Katalog docelowy na przewidywania i metryki (domyślnie: outputs).",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_THRESHOLD,
        help="Próg decyzyjny prawdopodobieństwa spamu (domyślnie: 0.5).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_full_pipeline(
        data_dir=args.data_dir,
        artifacts_dir=args.artifacts_dir,
        outputs_dir=args.outputs_dir,
        threshold=args.threshold,
    )
    meta = result["training"]["metadata"]
    metrics = result["evaluation"]["metrics"]
    cm = metrics["confusion_matrix"]

    print("1. Integralność danych: OK (train.csv i validation.csv zgodne z manifest.json)")
    print(
        f"2. Uczenie zakończone: {meta['train_samples']} wiadomości "
        f"({meta['word_features']} tokenów słownych + {meta['char_features']} 2-gramów znakowych)."
    )
    print(
        f"3. Ocena na {metrics['total_samples']} wiadomościach walidacyjnych "
        f"(próg={metrics['threshold']}):"
    )
    print(
        f"   Macierz pomyłek: TP={cm['tp']}, TN={cm['tn']}, FP={cm['fp']}, FN={cm['fn']}"
    )
    print(
        f"   Precision={metrics['precision']:.4f}, "
        f"Recall={metrics['recall']:.4f}, F1={metrics['f1']:.4f}"
    )
    print(f"4. Artefakty: {result['training']['paths']}")
    print(
        f"5. Wyniki: predictions={result['evaluation']['predictions_path']}, "
        f"metrics={result['evaluation']['metrics_path']}"
    )


if __name__ == "__main__":
    main()
