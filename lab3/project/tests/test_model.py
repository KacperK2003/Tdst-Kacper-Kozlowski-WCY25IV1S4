"""Testy behawioralne reprezentacji tekstu, uczenia modelu i zapisu artefaktów (Etap 2)."""

from __future__ import annotations

import json
from pathlib import Path

from src.model import (
    apply_threshold,
    build_vectorizer,
    predict_spam_proba,
    train_spam_classifier,
)
from src.train import run_training

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def test_vectorizer_combines_word_tokens_and_char_2grams_with_lowercasing() -> None:
    """Sprawdza lowercasing oraz jednoczesną obecność tokenów słownych i 2-gramów znakowych."""
    vectorizer = build_vectorizer()
    vectorizer.fit(["FREE Offer!!!", "Regular project update."])

    transformers = dict(vectorizer.transformer_list)
    word_vocab = transformers["word"].vocabulary_
    char_vocab = transformers["char"].vocabulary_

    assert "free" in word_vocab
    assert "FREE" not in word_vocab
    assert "!!" in char_vocab
    assert "fr" in char_vocab


def test_vectorizer_ignores_unseen_words_without_error() -> None:
    """Sprawdza, że słownik pochodzi tylko z treningu, a nieznane słowa są bezpiecznie pomijane."""
    vectorizer = build_vectorizer()
    vectorizer.fit(["hello world", "buy cheap pills"])
    transformers = dict(vectorizer.transformer_list)
    vocab_size_before = len(transformers["word"].vocabulary_) + len(
        transformers["char"].vocabulary_
    )

    transformed = vectorizer.transform(["zzzzzzzz qqqqqqqq"])
    vocab_size_after = len(transformers["word"].vocabulary_) + len(
        transformers["char"].vocabulary_
    )

    assert transformed.shape == (1, vocab_size_before)
    assert vocab_size_after == vocab_size_before
    assert float(transformed.sum()) == 0.0


def test_classifier_outputs_valid_probabilities_and_respects_threshold() -> None:
    """Sprawdza zakres prawdopodobieństw [0, 1] oraz wpływ zmiany progu bez ponownego uczenia."""
    texts = [
        "FREE money win prize now!!!",
        "Claim your free cash bonus!!!",
        "Limited time free offer!!!",
        "Team meeting notes from Monday",
        "Please review the attached specification",
        "Schedule for next week sprint",
    ]
    labels = ["spam", "spam", "spam", "ham", "ham", "ham"]

    vectorizer, classifier, _ = train_spam_classifier(texts, labels)
    probs = predict_spam_proba(vectorizer, classifier, ["FREE cash now!!!", "Team meeting notes"])

    assert len(probs) == 2
    assert all(0.0 <= p <= 1.0 for p in probs)
    assert probs[0] > probs[1]

    # Zmiana progu zmienia etykietę bez ponownego uczenia modelu
    assert apply_threshold(probs, threshold=0.0) == ["spam", "spam"]
    assert apply_threshold(probs, threshold=1.01) == ["ham", "ham"]


def test_run_training_creates_expected_artifacts(tmp_path: Path) -> None:
    """Sprawdza, że uruchomienie treningu na data/train.csv zapisuje niepuste artefakty."""
    result = run_training(data_dir=DATA_DIR, artifacts_dir=tmp_path, threshold=0.5)

    vectorizer_file = tmp_path / "vectorizer.joblib"
    model_file = tmp_path / "model.joblib"
    metadata_file = tmp_path / "metadata.json"

    assert vectorizer_file.is_file() and vectorizer_file.stat().st_size > 0
    assert model_file.is_file() and model_file.stat().st_size > 0
    assert metadata_file.is_file() and metadata_file.stat().st_size > 0

    meta = json.loads(metadata_file.read_text(encoding="utf-8"))
    assert meta["train_samples"] == 180
    assert meta["train_ham"] == 120
    assert meta["train_spam"] == 60
    assert meta["word_features"] > 0
    assert meta["char_features"] > 0
    assert meta["threshold"] == 0.5
    assert result["metadata"]["total_features"] == meta["word_features"] + meta["char_features"]
