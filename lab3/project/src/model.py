"""Reprezentacja tekstu (TF-IDF: tokeny słowne + 2-gramy znakowe) i model regresji logistycznej."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion

DEFAULT_THRESHOLD = 0.5
DEFAULT_RANDOM_STATE = 2026
LABEL_TO_INT = {"ham": 0, "spam": 1}
INT_TO_LABEL = {0: "ham", 1: "spam"}


@dataclass(frozen=True)
class ModelConfig:
    """Konfiguracja reprezentacji tekstu i modelu regresji logistycznej."""

    word_lowercase: bool = True
    char_lowercase: bool = True
    include_char_ngrams: bool = True
    char_ngram_range: tuple[int, int] = (2, 2)
    min_df: int = 1
    c_value: float = 1.0
    threshold: float = DEFAULT_THRESHOLD
    random_state: int = DEFAULT_RANDOM_STATE


def build_vectorizer(config: ModelConfig | None = None) -> FeatureUnion:
    """Buduje przekształtnik TF-IDF łączący tokeny słowne i 2-gramy znakowe."""
    cfg = config or ModelConfig()
    transformers: list[tuple[str, TfidfVectorizer]] = [
        (
            "word",
            TfidfVectorizer(
                lowercase=cfg.word_lowercase,
                analyzer="word",
                min_df=cfg.min_df,
            ),
        )
    ]
    if cfg.include_char_ngrams:
        transformers.append(
            (
                "char",
                TfidfVectorizer(
                    lowercase=cfg.char_lowercase,
                    analyzer="char",
                    ngram_range=cfg.char_ngram_range,
                    min_df=cfg.min_df,
                ),
            )
        )
    return FeatureUnion(transformers)


def build_classifier(config: ModelConfig | None = None) -> LogisticRegression:
    """Buduje klasyfikator regresji logistycznej z regularyzacją L2."""
    cfg = config or ModelConfig()
    return LogisticRegression(
        C=cfg.c_value,
        solver="lbfgs",
        max_iter=1000,
        random_state=cfg.random_state,
    )


def encode_labels(labels: list[str]) -> list[int]:
    """Zamienia etykiety tekstowe ('ham'/'spam') na wartości binarne (0/1)."""
    return [LABEL_TO_INT[label] for label in labels]


def train_spam_classifier(
    texts: list[str],
    labels: list[str],
    config: ModelConfig | None = None,
) -> tuple[FeatureUnion, LogisticRegression, dict[str, Any]]:
    """Dopasowuje wektoryzator TF-IDF i model regresji logistycznej na danych treningowych."""
    cfg = config or ModelConfig()
    vectorizer = build_vectorizer(cfg)
    x_train = vectorizer.fit_transform(texts)
    y_train = encode_labels(labels)

    classifier = build_classifier(cfg)
    classifier.fit(x_train, y_train)

    transformer_map = dict(vectorizer.transformer_list)
    word_features = len(transformer_map["word"].vocabulary_)
    char_features = (
        len(transformer_map["char"].vocabulary_) if "char" in transformer_map else 0
    )

    metadata: dict[str, Any] = {
        "model_type": "LogisticRegression (L2)",
        "train_samples": len(texts),
        "train_ham": sum(1 for y in y_train if y == 0),
        "train_spam": sum(1 for y in y_train if y == 1),
        "word_features": word_features,
        "char_features": char_features,
        "total_features": int(x_train.shape[1]),
        "threshold": cfg.threshold,
        "label_mapping": LABEL_TO_INT,
        "config": asdict(cfg),
    }
    return vectorizer, classifier, metadata


def predict_spam_proba(
    vectorizer: FeatureUnion,
    classifier: LogisticRegression,
    texts: list[str],
) -> list[float]:
    """Zwraca prawdopodobieństwo klasy 'spam' dla każdej wiadomości."""
    x_features = vectorizer.transform(texts)
    spam_index = list(classifier.classes_).index(LABEL_TO_INT["spam"])
    probs = classifier.predict_proba(x_features)[:, spam_index]
    return [float(p) for p in probs]


def apply_threshold(
    probabilities: list[float],
    threshold: float = DEFAULT_THRESHOLD,
) -> list[str]:
    """Zamienia prawdopodobieństwa spamu na etykiety ('spam'/'ham') wg progu decyzyjnego."""
    return ["spam" if prob >= threshold else "ham" for prob in probabilities]


def save_artifacts(
    vectorizer: FeatureUnion,
    classifier: LogisticRegression,
    metadata: dict[str, Any],
    artifacts_dir: Path | str = Path("artifacts"),
) -> dict[str, Path]:
    """Zapisuje dopasowany wektoryzator, wytrenowany model i metadane do artifacts_dir."""
    target = Path(artifacts_dir)
    target.mkdir(parents=True, exist_ok=True)

    vectorizer_path = target / "vectorizer.joblib"
    model_path = target / "model.joblib"
    metadata_path = target / "metadata.json"

    joblib.dump(vectorizer, vectorizer_path)
    joblib.dump(classifier, model_path)
    metadata_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return {
        "vectorizer": vectorizer_path,
        "model": model_path,
        "metadata": metadata_path,
    }


def load_artifacts(
    artifacts_dir: Path | str = Path("artifacts"),
) -> tuple[FeatureUnion, LogisticRegression, dict[str, Any]]:
    """Wczytuje wcześniej zapisany wektoryzator, model i metadane bez ponownego uczenia."""
    target = Path(artifacts_dir)
    vectorizer = joblib.load(target / "vectorizer.joblib")
    classifier = joblib.load(target / "model.joblib")
    metadata = json.loads((target / "metadata.json").read_text(encoding="utf-8"))
    return vectorizer, classifier, metadata
