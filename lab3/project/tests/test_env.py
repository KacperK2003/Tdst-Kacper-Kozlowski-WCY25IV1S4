"""Testy weryfikujące środowisko Pythona oraz kluczowe biblioteki ML."""

from __future__ import annotations

import sys
from pathlib import Path


def test_running_in_project_venv() -> None:
    """Sprawdza, czy testy są uruchamiane z lokalnego środowiska .venv."""
    executable = Path(sys.executable).resolve()
    assert ".venv" in executable.parts, (
        f"Oczekiwano uruchomienia z .venv, aktualny interpreter: {executable}"
    )


def test_required_libraries_import_and_smoke_pipeline() -> None:
    """Sprawdza importy oraz minimalne dopasowanie TF-IDF + LogisticRegression."""
    import joblib  # noqa: F401
    import pytest  # noqa: F401
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
    from sklearn.pipeline import FeatureUnion

    texts = [
        "Free money now!!! Click here!!!",
        "Win a free prize today!!!",
        "Meeting agenda for tomorrow morning",
        "Please review the project report",
    ]
    labels = [1, 1, 0, 0]

    features = FeatureUnion(
        [
            ("word", TfidfVectorizer(lowercase=True, analyzer="word")),
            ("char", TfidfVectorizer(lowercase=True, analyzer="char", ngram_range=(2, 2))),
        ]
    )
    matrix = features.fit_transform(texts)
    clf = LogisticRegression(random_state=2026)
    clf.fit(matrix, labels)

    probs = clf.predict_proba(matrix)
    preds = clf.predict(matrix)

    assert probs.shape == (4, 2)
    assert ((probs >= 0.0) & (probs <= 1.0)).all()
    assert confusion_matrix(labels, preds).sum() == 4
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, preds, average="binary", zero_division=0
    )
    assert 0.0 <= precision <= 1.0
    assert 0.0 <= recall <= 1.0
    assert 0.0 <= f1 <= 1.0
