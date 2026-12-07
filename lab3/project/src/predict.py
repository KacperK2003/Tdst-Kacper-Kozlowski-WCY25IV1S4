"""Predykcja na podstawie wcześniej zapisanego wektoryzatora i modelu (bez ponownego uczenia)."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from src.model import apply_threshold, load_artifacts, predict_spam_proba


def predict_texts(
    texts: list[str],
    artifacts_dir: Path | str = Path("artifacts"),
    threshold: float | None = None,
) -> list[dict[str, Any]]:
    """Wczytuje zapisane artefakty i zwraca prawdopodobieństwo spamu oraz etykietę dla każdego tekstu."""
    vectorizer, classifier, metadata = load_artifacts(artifacts_dir)
    effective_threshold = (
        float(metadata["threshold"]) if threshold is None else float(threshold)
    )
    probabilities = predict_spam_proba(vectorizer, classifier, texts)
    labels = apply_threshold(probabilities, threshold=effective_threshold)
    return [
        {
            "spam_probability": prob,
            "predicted_label": label,
            "threshold": effective_threshold,
        }
        for prob, label in zip(probabilities, labels)
    ]


def save_predictions_csv(
    message_ids: list[str],
    predictions: list[dict[str, Any]],
    output_path: Path | str,
) -> Path:
    """Zapisuje listę przewidywań powiązaną z message_id do pliku CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["message_id", "spam_probability", "predicted_label"],
        )
        writer.writeheader()
        for message_id, pred in zip(message_ids, predictions):
            writer.writerow(
                {
                    "message_id": message_id,
                    "spam_probability": f"{pred['spam_probability']:.12f}",
                    "predicted_label": pred["predicted_label"],
                }
            )
    return path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Klasyfikacja pojedynczej wiadomości na podstawie zapisanego modelu."
    )
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        "--text",
        type=str,
        help="Treść wiadomości do sklasyfikowania.",
    )
    source_group.add_argument(
        "--text-file",
        type=Path,
        help="Ścieżka do pliku tekstowego (UTF-8) z treścią wiadomości.",
    )
    parser.add_argument(
        "--artifacts-dir",
        type=Path,
        default=Path("artifacts"),
        help="Katalog z zapisanymi artefaktami modelu (domyślnie: artifacts).",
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
    text = (
        args.text
        if args.text is not None
        else args.text_file.read_text(encoding="utf-8")
    )
    result = predict_texts(
        [text],
        artifacts_dir=args.artifacts_dir,
        threshold=args.threshold,
    )[0]
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
