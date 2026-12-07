"""Wczytywanie i walidacja danych wejściowych z katalogu data/."""

from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

VALID_LABELS = {"ham", "spam"}
REQUIRED_COLUMNS = ("message_id", "text", "label")


@dataclass(frozen=True)
class DatasetSplit:
    """Rozdzielone kolumny pojedynczego zbioru wiadomości."""

    message_ids: list[str]
    texts: list[str]
    labels: list[str]

    def __len__(self) -> int:
        return len(self.message_ids)


def load_dataset(csv_path: Path | str) -> DatasetSplit:
    """Wczytuje plik CSV (UTF-8) i rozdziela message_id, text oraz label."""
    path = Path(csv_path)
    message_ids: list[str] = []
    texts: list[str] = []
    labels: list[str] = []

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or any(
            col not in reader.fieldnames for col in REQUIRED_COLUMNS
        ):
            raise ValueError(
                f"Plik {path} musi zawierać kolumny {REQUIRED_COLUMNS}, "
                f"znaleziono: {reader.fieldnames}"
            )

        for row_idx, row in enumerate(reader, start=2):
            message_id = (row["message_id"] or "").strip()
            text = row["text"]
            label = (row["label"] or "").strip()

            if not message_id:
                raise ValueError(f"Pusty message_id w pliku {path}, wiersz {row_idx}")
            if text is None or not text.strip():
                raise ValueError(f"Pusty text w pliku {path}, wiersz {row_idx}")
            if label not in VALID_LABELS:
                raise ValueError(
                    f"Nieznana etykieta '{label}' w pliku {path}, wiersz {row_idx}"
                )

            message_ids.append(message_id)
            texts.append(text)
            labels.append(label)

    return DatasetSplit(message_ids=message_ids, texts=texts, labels=labels)


def load_train_validation(
    data_dir: Path | str = Path("data"),
) -> tuple[DatasetSplit, DatasetSplit]:
    """Wczytuje oryginalny podział train.csv i validation.csv bez modyfikacji."""
    base = Path(data_dir)
    train = load_dataset(base / "train.csv")
    validation = load_dataset(base / "validation.csv")
    return train, validation


def compute_sha256(file_path: Path | str) -> str:
    """Wylicza sumę kontrolną SHA-256 pliku."""
    hasher = hashlib.sha256()
    with Path(file_path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_data_checksums(data_dir: Path | str = Path("data")) -> dict[str, bool]:
    """Sprawdza zgodność sum SHA-256 plików CSV z data/manifest.json."""
    base = Path(data_dir)
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    results: dict[str, bool] = {}
    for filename, meta in manifest["files"].items():
        actual = compute_sha256(base / filename)
        results[filename] = actual == meta["sha256"]
    return results
