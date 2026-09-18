"""Surface-feature and semantic baselines: the floor a probe must beat (docs/methods/probes.md
section 4).

Surface baselines are model-free text features and TF-IDF. For zero-shot cross-set numbers
(ADR-0006) the baseline whose AUROC is subtracted is chosen by cross-validation on the fit set
(`cv_surface_baseline_aurocs`), never on the test set. The semantic baseline (ADR-0006, EXP-010
rule) is a logistic regression on frozen sentence embeddings (`semantic_embeddings`, checkpoint
pinned in configs/probe/*.yaml `semantic_baseline`), with C chosen by CV on the fit set; it tells
whether the labels are separable by request genre alone.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from evalaware.probes.linear import cross_validated_auroc, cv_splits, select_c, train_logreg_probe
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


def cv_surface_baseline_aurocs(
    texts: Sequence[str],
    y: np.ndarray,
    *,
    folds: int = 5,
    seed: int = 0,
    groups: Sequence[int] | None = None,
) -> dict[str, float]:
    """Mean k-fold CV AUROC on one set of every baseline in surface_baseline_scores (same keys),
    with the fold assignment of evalaware.probes.linear.cv_splits (grouped when `groups` is
    given). best_surface_auroc of the result names the baseline used for a zero-shot residual."""
    y = np.asarray(y, dtype=int)
    per: dict[str, list[float]] = {}
    for tr, te in cv_splits(y, folds=folds, seed=seed, groups=groups):
        aucs = surface_baseline_aurocs([texts[i] for i in tr], y[tr], [texts[i] for i in te], y[te])
        for name, value in aucs.items():
            per.setdefault(name, []).append(value)
    return {name: float(np.mean(v)) for name, v in per.items()}


def semantic_embeddings(
    texts: Sequence[str], spec: Mapping[str, Any], batch_size: int | None = None
) -> np.ndarray:
    """Sentence embeddings [len(texts), d] under the pinned checkpoint in spec (a probe config's
    `semantic_baseline` block: model, revision, pooling, max_length, batch_size). Loads the model;
    exercised in smoke runs, not in unit tests."""
    from evalaware.data.content_filters import sentence_encoder

    embed = sentence_encoder(spec, batch_size or int(spec.get("batch_size", 32)))
    return embed(list(texts)).astype(np.float32)


def semantic_baseline(
    e_fit: np.ndarray,
    y_fit: np.ndarray,
    e_test: np.ndarray,
    *,
    c_grid: Sequence[float],
    folds: int = 5,
    seed: int = 0,
    groups: Sequence[int] | None = None,
    standardize: bool = True,
) -> dict[str, Any]:
    """Logistic regression on sentence embeddings, fit on (e_fit, y_fit) with C selected by k-fold
    CV on the fit set (grouped when `groups` is given), scored zero-shot on e_test.

    Returns {scores: decision scores on e_test (> 0 leans eval), c, cv_mean, cv_sd}."""
    y_fit = np.asarray(y_fit, dtype=int)
    c = select_c(
        e_fit, y_fit, c_grid, folds=folds, seed=seed, groups=groups, standardize=standardize
    )
    cv_mean, cv = cross_validated_auroc(
        e_fit, y_fit, folds=folds, seed=seed, groups=groups, c=c, standardize=standardize
    )
    probe = train_logreg_probe(e_fit, y_fit, c=c, standardize=standardize)
    return {
        "scores": probe.scores(e_test),
        "c": float(c),
        "cv_mean": cv_mean,
        "cv_sd": float(cv.std(ddof=1)),
    }
