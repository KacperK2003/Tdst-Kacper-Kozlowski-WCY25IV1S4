"""Skrypt uczenia modelu klasyfikacji spamu i zapisu artefaktów (Kroki 2-3 planu)."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from src.data import load_dataset
from src.model import (
    DEFAULT_THRESHOLD,
    ModelConfig,
    save_artifacts,
    train_spam_classifier,
)


def run_training(
    data_dir: Path | str = Path("data"),
    artifacts_dir: Path | str = Path("artifacts"),
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, Any]:
    """Trenuje model wyłącznie na data/train.csv i zapisuje artefakty."""
    train_split = load_dataset(Path(data_dir) / "train.csv")
    config = ModelConfig(threshold=threshold)
    vectorizer, classifier, metadata = train_spam_classifier(
        train_split.texts,
        train_split.labels,
        config=config,
    )
    paths = save_artifacts(vectorizer, classifier, metadata, artifacts_dir=artifacts_dir)
    return {"metadata": metadata, "paths": {k: str(v) for k, v in paths.items()}}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Uczenie modelu regresji logistycznej na data/train.csv i zapis artefaktów."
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
        help="Katalog docelowy na zapisane artefakty (domyślnie: artifacts).",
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
    result = run_training(
        data_dir=args.data_dir,
        artifacts_dir=args.artifacts_dir,
        threshold=args.threshold,
    )
    meta = result["metadata"]
    print(
        f"Zakończono uczenie na {meta['train_samples']} wiadomościach "
        f"(ham: {meta['train_ham']}, spam: {meta['train_spam']})."
    )
    print(
        f"Cechy TF-IDF: {meta['word_features']} tokenów słownych + "
        f"{meta['char_features']} 2-gramów znakowych = {meta['total_features']} cech."
    )
    print(f"Zapisano artefakty: {result['paths']}")


if __name__ == "__main__":
    main()
