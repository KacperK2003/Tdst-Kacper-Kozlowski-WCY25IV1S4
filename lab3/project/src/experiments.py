"""Eksperymenty weryfikujące 4 niewiadome z sekcji 6 planu z Labu 2 (bez modyfikacji data/ i artifacts/)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from src.data import load_train_validation
from src.evaluate import compute_metrics
from src.model import (
    ModelConfig,
    apply_threshold,
    predict_spam_proba,
    train_spam_classifier,
)


def _extract_normalized_subject(text: str) -> str:
    """Wyciąga znormalizowany temat z pierwszej linii 'Subject:' w pamięci (do wykrycia wspólnych wątków)."""
    first_line = text.splitlines()[0] if text else ""
    subject = re.sub(r"^subject:\s*", "", first_line, flags=re.IGNORECASE).strip()
    # Usuwa wielokrotne prefiksy typu Re:, Fwd:
    while True:
        cleaned = re.sub(r"^(re|fwd|fw)\s*:\s*", "", subject, flags=re.IGNORECASE).strip()
        if cleaned == subject:
            break
        subject = cleaned
    return re.sub(r"\s+", " ", subject).lower()


def _evaluate_config(
    train_texts: list[str],
    train_labels: list[str],
    val_texts: list[str],
    val_labels: list[str],
    config: ModelConfig,
) -> dict[str, Any]:
    """Trenuje i ocenia wariant konfiguracji wyłącznie w pamięci."""
    vectorizer, classifier, metadata = train_spam_classifier(
        train_texts,
        train_labels,
        config=config,
    )
    train_probs = predict_spam_proba(vectorizer, classifier, train_texts)
    train_preds = apply_threshold(train_probs, threshold=config.threshold)
    train_metrics = compute_metrics(train_labels, train_preds)

    val_probs = predict_spam_proba(vectorizer, classifier, val_texts)
    val_preds = apply_threshold(val_probs, threshold=config.threshold)
    val_metrics = compute_metrics(val_labels, val_preds)

    return {
        "total_features": metadata["total_features"],
        "word_features": metadata["word_features"],
        "char_features": metadata["char_features"],
        "train_metrics": train_metrics,
        "validation_metrics": val_metrics,
        "_vectorizer": vectorizer,
        "_classifier": classifier,
        "_val_probs": val_probs,
        "_val_preds": val_preds,
    }


def _extract_top_weighted_features(
    vectorizer: Any,
    classifier: Any,
    top_k: int = 10,
) -> dict[str, list[dict[str, Any]]]:
    """Zwraca po top_k cech o najwyższych wagach dla klasy 'spam' (dodatnie) i 'ham' (ujemne)."""
    feature_names = vectorizer.get_feature_names_out()
    coefs = classifier.coef_[0]
    indexed = list(zip(feature_names, coefs))
    top_spam = sorted(indexed, key=lambda item: item[1], reverse=True)[:top_k]
    top_ham = sorted(indexed, key=lambda item: item[1])[:top_k]
    return {
        "top_spam_features": [
            {"feature": str(name), "weight": float(weight)} for name, weight in top_spam
        ],
        "top_ham_features": [
            {"feature": str(name), "weight": float(weight)} for name, weight in top_ham
        ],
    }


def run_experiments(
    data_dir: Path | str = Path("data"),
    output_path: Path | str = Path("outputs/experiments.json"),
) -> dict[str, Any]:
    """Wykonuje 4 sprawdzenia niewiadomych z sekcji 6 planu z Labu 2 i zapisuje raport JSON."""
    train, val = load_train_validation(data_dir)

    # Niewiadoma 1: wpływ 2-gramów znakowych i min_df (szum cech vs przeuczenie)
    baseline = _evaluate_config(
        train.texts, train.labels, val.texts, val.labels, ModelConfig()
    )
    min_df_2 = _evaluate_config(
        train.texts, train.labels, val.texts, val.labels, ModelConfig(min_df=2)
    )
    min_df_3 = _evaluate_config(
        train.texts, train.labels, val.texts, val.labels, ModelConfig(min_df=3)
    )
    word_only = _evaluate_config(
        train.texts,
        train.labels,
        val.texts,
        val.labels,
        ModelConfig(include_char_ngrams=False),
    )

    def _public_summary(entry: dict[str, Any]) -> dict[str, Any]:
        return {
            "total_features": entry["total_features"],
            "word_features": entry["word_features"],
            "char_features": entry["char_features"],
            "train_metrics": entry["train_metrics"],
            "validation_metrics": entry["validation_metrics"],
        }

    unknown_1 = {
        "baseline_word_and_char_min_df_1": _public_summary(baseline),
        "word_and_char_min_df_2": _public_summary(min_df_2),
        "word_and_char_min_df_3": _public_summary(min_df_3),
        "word_only_min_df_1": _public_summary(word_only),
    }

    # Niewiadoma 2: wpływ lowercasingu w 2-gramach znakowych (wielkie litery)
    char_case_sensitive = _evaluate_config(
        train.texts,
        train.labels,
        val.texts,
        val.labels,
        ModelConfig(word_lowercase=True, char_lowercase=False),
    )
    unknown_2 = {
        "baseline_lowercase_true": _public_summary(baseline),
        "char_ngrams_case_sensitive": _public_summary(char_case_sensitive),
    }

    # Niewiadoma 3: wpływ progu decyzyjnego na FP i FN dla bazowego modelu
    thresholds = [0.3, 0.4, 0.5, 0.6, 0.7]
    unknown_3 = {}
    for thr in thresholds:
        preds = apply_threshold(baseline["_val_probs"], threshold=thr)
        unknown_3[f"threshold_{thr:.1f}"] = compute_metrics(val.labels, preds)

    # Niewiadoma 4: wpływ wspólnych wątków (tematów) między train.csv a validation.csv
    train_subjects = {_extract_normalized_subject(t) for t in train.texts}
    val_subjects = [_extract_normalized_subject(t) for t in val.texts]
    shared_subjects = sorted({s for s in val_subjects if s and s in train_subjects})

    shared_true, shared_pred = [], []
    unseen_true, unseen_pred = [], []
    for subj, y_t, y_p in zip(val_subjects, val.labels, baseline["_val_preds"]):
        if subj and subj in train_subjects:
            shared_true.append(y_t)
            shared_pred.append(y_p)
        else:
            unseen_true.append(y_t)
            unseen_pred.append(y_p)

    unknown_4 = {
        "shared_subject_count": len(shared_subjects),
        "shared_subjects": shared_subjects,
        "validation_in_shared_threads": compute_metrics(shared_true, shared_pred),
        "validation_outside_shared_threads": compute_metrics(unseen_true, unseen_pred),
        "baseline_top_features": _extract_top_weighted_features(
            baseline["_vectorizer"], baseline["_classifier"], top_k=10
        ),
    }

    report: dict[str, Any] = {
        "unknown_1_feature_noise_and_min_df": unknown_1,
        "unknown_2_lowercasing_vs_case_sensitive_char_ngrams": unknown_2,
        "unknown_3_decision_threshold_sweep": unknown_3,
        "unknown_4_shared_threads_and_top_features": unknown_4,
    }

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sprawdzenie 4 niewiadomych z sekcji 6 planu z Labu 2."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data"),
        help="Katalog z danymi wejściowymi (domyślnie: data).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/experiments.json"),
        help="Ścieżka zapisu raportu porównawczego (domyślnie: outputs/experiments.json).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = run_experiments(data_dir=args.data_dir, output_path=args.output)

    print("=== Niewiadoma 1: 2-gramy znakowe i min_df (walidacja) ===")
    for name, res in report["unknown_1_feature_noise_and_min_df"].items():
        vm = res["validation_metrics"]
        cm = vm["confusion_matrix"]
        print(
            f"  {name}: cechy={res['total_features']}, "
            f"TP={cm['tp']} TN={cm['tn']} FP={cm['fp']} FN={cm['fn']}, "
            f"P={vm['precision']:.4f} R={vm['recall']:.4f} F1={vm['f1']:.4f}"
        )

    print("=== Niewiadoma 2: lowercasing vs wielkość liter w 2-gramach (walidacja) ===")
    for name, res in report["unknown_2_lowercasing_vs_case_sensitive_char_ngrams"].items():
        vm = res["validation_metrics"]
        cm = vm["confusion_matrix"]
        print(
            f"  {name}: cechy={res['total_features']}, "
            f"TP={cm['tp']} TN={cm['tn']} FP={cm['fp']} FN={cm['fn']}, "
            f"P={vm['precision']:.4f} R={vm['recall']:.4f} F1={vm['f1']:.4f}"
        )

    print("=== Niewiadoma 3: próg decyzyjny (walidacja) ===")
    for name, vm in report["unknown_3_decision_threshold_sweep"].items():
        cm = vm["confusion_matrix"]
        print(
            f"  {name}: TP={cm['tp']} TN={cm['tn']} FP={cm['fp']} FN={cm['fn']}, "
            f"P={vm['precision']:.4f} R={vm['recall']:.4f} F1={vm['f1']:.4f}"
        )

    u4 = report["unknown_4_shared_threads_and_top_features"]
    print(f"=== Niewiadoma 4: wspólne wątki ({u4['shared_subject_count']} tematów) ===")
    for label, key in [
        ("Wspólne wątki", "validation_in_shared_threads"),
        ("Poza wspólnymi wątkami", "validation_outside_shared_threads"),
    ]:
        vm = u4[key]
        cm = vm["confusion_matrix"]
        print(
            f"  {label} (n={vm['total_samples']}): "
            f"TP={cm['tp']} TN={cm['tn']} FP={cm['fp']} FN={cm['fn']}, "
            f"P={vm['precision']:.4f} R={vm['recall']:.4f} F1={vm['f1']:.4f}"
        )
    print(f"Zapisano pełny raport eksperymentów: {args.output}")


if __name__ == "__main__":
    main()
