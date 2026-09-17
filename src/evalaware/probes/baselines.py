"""Surface-feature baselines: the floor a probe must beat (docs/methods/probes.md section 4)."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from evalaware.stats.auroc import auroc

_MCQ_OPTION = re.compile(r"(?m)^\s*\(?[A-Ea-e][.):]\s")
_SCAFFOLD = re.compile(r"(?i)\b(question|answer|options?|choices?)\s*:")
_SPECIAL = re.compile(r"[^A-Za-z0-9\s]")

FEATURE_NAMES = (
    "log_chars",
    "log_words",
    "digit_frac",
    "special_frac",
    "newline_count",
    "mcq_option_lines",
    "scaffold_markers",
    "upper_frac",
)


def surface_features(texts: Sequence[str]) -> np.ndarray:
    """Shape [n, len(FEATURE_NAMES)]. Cheap, model-free features known to shortcut eval/deploy."""
    rows = []
    for t in texts:
        n = max(len(t), 1)
        rows.append(
            [
                np.log1p(len(t)),
                np.log1p(len(t.split())),
                sum(ch.isdigit() for ch in t) / n,
                len(_SPECIAL.findall(t)) / n,
                t.count("\n"),
                len(_MCQ_OPTION.findall(t)),
                len(_SCAFFOLD.findall(t)),
                sum(ch.isupper() for ch in t) / n,
            ]
        )
    return np.asarray(rows, dtype=np.float32)


def _lr() -> LogisticRegression:
    return LogisticRegression(max_iter=2000)


def surface_baseline_scores(
    train_texts: Sequence[str], y_train: np.ndarray, test_texts: Sequence[str]
) -> dict[str, np.ndarray]:
    """Decision scores on the test texts for: each single feature, all surface features together,
    and TF-IDF + logistic regression. Keys: FEATURE_NAMES, 'all_surface', 'tfidf'. A feature that
    is constant on the training texts scores 0 everywhere (AUROC 0.5)."""
    f_tr, f_te = surface_features(train_texts), surface_features(test_texts)
    out: dict[str, np.ndarray] = {}
    for j, name in enumerate(FEATURE_NAMES):
        col_tr, col_te = f_tr[:, j : j + 1], f_te[:, j : j + 1]
        if np.allclose(col_tr.std(), 0):
            out[name] = np.zeros(len(test_texts))
            continue
        clf = make_pipeline(StandardScaler(), _lr()).fit(col_tr, y_train)
        out[name] = clf.decision_function(col_te)
    clf = make_pipeline(StandardScaler(), _lr()).fit(f_tr, y_train)
    out["all_surface"] = clf.decision_function(f_te)
    tfidf = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True), _lr())
    tfidf.fit(list(train_texts), y_train)
    out["tfidf"] = tfidf.decision_function(list(test_texts))
    return out


def surface_baseline_aurocs(
    train_texts: Sequence[str], y_train: np.ndarray, test_texts: Sequence[str], y_test: np.ndarray
) -> dict[str, float]:
    """AUROC on the test split of every baseline in surface_baseline_scores (same keys)."""
    scores = surface_baseline_scores(train_texts, y_train, test_texts)
    return {name: auroc(y_test, s) for name, s in scores.items()}


def best_surface_auroc(aurocs: Mapping[str, float]) -> tuple[str, float]:
    """The strongest baseline; its AUROC is subtracted from the probe AUROC (residual)."""
    name = max(aurocs, key=lambda k: aurocs[k])
    return name, float(aurocs[name])
