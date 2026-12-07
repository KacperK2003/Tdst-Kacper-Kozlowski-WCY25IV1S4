"""Testy poprawności wczytywania oraz integralności zbioru danych."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from src.data import load_train_validation, verify_data_checksums

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def test_original_data_checksums_match_manifest() -> None:
    """Sprawdza, że pliki data/train.csv i data/validation.csv nie zostały zmodyfikowane."""
    results = verify_data_checksums(DATA_DIR)
    assert results == {"train.csv": True, "validation.csv": True}


def test_train_and_validation_counts_and_disjointness() -> None:
    """Sprawdza liczebności klas, brak duplikatów ID i rozłączność zbiorów."""
    train, validation = load_train_validation(DATA_DIR)

    assert len(train) == 180
    assert Counter(train.labels) == {"ham": 120, "spam": 60}

    assert len(validation) == 60
    assert Counter(validation.labels) == {"ham": 40, "spam": 20}

    train_ids = set(train.message_ids)
    val_ids = set(validation.message_ids)
    assert len(train_ids) == 180
    assert len(val_ids) == 60
    assert train_ids.isdisjoint(val_ids)
