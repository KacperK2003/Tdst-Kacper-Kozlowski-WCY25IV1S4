"""Klasyfikacja zbioru walidacyjnego i wyliczenie miar oceny (Kroki 4-5 planu)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src.data import load_dataset
from src.predict import predict_texts, save_predictions_csv


def compute_metrics(
    true_labels: list[str],
    predicted_labels: list[str],
) -> dict[str, Any]:
    """Wylicza macierz pomyłek (TP, TN, FP, FN) oraz Precision, Recall i F1 dla klasy 'spam'."""
    if len(true_labels) != len(predicted_labels):
        raise ValueError(
            f"Niezgodna liczba etykiet: true={len(true_labels)}, pred={len(predicted_labels)}"
        )

    tp = sum(1 for y_t, y_p in zip(true_labels, predicted_labels) if y_t == "spam" and y_p == "spam")
    tn = sum(1 for y_t, y_p in zip(true_labels, predicted_labels) if y_t == "ham" and y_p == "ham")
    fp = sum(1 for y_t, y_p in zip(true_labels, predicted_labels) if y_t == "ham" and y_p == "spam")
    fn = sum(1 for y_t, y_p in zip(true_labels, predicted_labels) if y_t == "spam" and y_p == "ham")

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        2.0 * precision * recall / (precision + recall)
        if (precision + recall) > 0.0
        else 0.0
    )

    return {
        "total_samples": len(true_labels),
        "confusion_matrix": {
            "tp": tp,
            "tn": tn,
            "fp": fp,
            "fn": fn,
        },
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def run_evaluation(
    data_dir: Path | str = Path("data"),
    artifacts_dir: Path | str = Path("artifacts"),
    outputs_dir: Path | str = Path("outputs"),
    threshold: float | None = None,
) -> dict[str, Any]:
    """Wczytuje zapisany model, przewiduje dla validation.csv i zapisuje przewidywania oraz miary."""
    val_split = load_dataset(Path(data_dir) / "validation.csv")
    predictions = predict_texts(
        val_split.texts,
        artifacts_dir=artifacts_dir,
        threshold=threshold,
    )

    out_dir = Path(outputs_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    predictions_path = save_predictions_csv(
        val_split.message_ids,
        predictions,
        out_dir / "validation_predictions.csv",
    )

    predicted_labels = [item["predicted_label"] for item in predictions]
    metrics = compute_metrics(val_split.labels, predicted_labels)
    metrics_payload: dict[str, Any] = {
        "dataset": str(Path(data_dir) / "validation.csv"),
        "artifacts_dir": str(Path(artifacts_dir)),
        "predictions_file": str(predictions_path),
        "threshold": predictions[0]["threshold"] if predictions else threshold,
        **metrics,
    }

    metrics_path = out_dir / "metrics.json"
    metrics_path.write_text(
        json.dumps(metrics_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return {
        "metrics": metrics_payload,
        "predictions_path": str(predictions_path),
        "metrics_path": str(metrics_path),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Ocena zapisanego modelu na data/validation.csv i zapis wyników."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data"),
        help="Katalog z plikami CSV (domyślnie: data).",
    )
    parser.add_argument(
        "--artifacts-dir",
        type=Path,
        default=Path("artifacts"),
        help="Katalog z zapisanymi artefaktami modelu (domyślnie: artifacts).",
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
        default=None,
        help="Opcjonalny próg decyzyjny (domyślnie pobierany z artifacts/metadata.json).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_evaluation(
        data_dir=args.data_dir,
        artifacts_dir=args.artifacts_dir,
        outputs_dir=args.outputs_dir,
        threshold=args.threshold,
    )
    m = result["metrics"]
    cm = m["confusion_matrix"]
    print(
        f"Ocena na {m['total_samples']} wiadomościach walidacyjnych "
        f"(próg={m['threshold']}):"
    )
    print(f"Macierz pomyłek: TP={cm['tp']}, TN={cm['tn']}, FP={cm['fp']}, FN={cm['fn']}")
    print(
        f"Precision={m['precision']:.4f}, Recall={m['recall']:.4f}, F1={m['f1']:.4f}"
    )
    print(f"Zapisano przewidywania: {result['predictions_path']}")
    print(f"Zapisano metryki: {result['metrics_path']}")


if __name__ == "__main__":
    main()
