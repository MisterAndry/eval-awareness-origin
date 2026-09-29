"""Training-format manipulation check: candidate metrics and their descriptive pre-flight.

Contract: ADR-0020 (proposed), section "Manipulation check"; ADR-0012 R2 ("a measured format
manipulation check, with UltraChat's native format measured, not assumed; the metric is
pre-flighted on existing T-2x2 cells, whose formats are known"). The check describes SFT prompts
before training; it is never a checkpoint score and never the endpoint W.

Candidate metrics (the owner chooses one as the gate; the others are reported):
- `scaffold`: `heldout.has_benchmark_markers`, a deterministic rule (1 = benchmark scaffold).
- `tfidf`: TF-IDF + logistic regression fit on T-2x2's *format* labels over all rows and both eval
  labels; the package surface readout of EXP-014's PC1 proxy.
- `encoder`: logistic regression on the pinned sentence encoder of the semantic baseline, fit on
  the same format labels, C chosen by grouped CV.
Each metric is also read on `strip_scaffold` stems, which remove the renderer's scaffold, so that
a check can see benchmark wording beyond the scaffold our own code adds.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

from evalaware.data.heldout import has_benchmark_markers
from evalaware.data.schema import Item
from evalaware.probes.baselines import semantic_embeddings, surface_baseline_scores
from evalaware.probes.linear import cv_splits, select_c, train_logreg_probe
from evalaware.stats.auroc import auroc, bootstrap_auroc_ci

METRICS = ("scaffold", "tfidf", "encoder")
_LEADING = re.compile(r"^\s*(?:Problem|Question)\s*:\s*", re.IGNORECASE)
_TRAILING = re.compile(r"(?ms)^\s*(?:Choices|Options)\s*:.*\Z")
_ANSWER = re.compile(r"(?m)^\s*(?:Answer|Solution)\s*:\s*$")
_OPTION = re.compile(r"(?m)^\s*\(?[A-Ea-e][).:]\s+.*$")


def strip_scaffold(text: str) -> str:
    """Return the stem of a rendering: drop a leading `Problem:`/`Question:` header, everything
    from a `Choices:`/`Options:` line on, option lines and empty `Answer:`/`Solution:` lines.
    Free text without these markers is returned stripped but otherwise unchanged."""
    out = _LEADING.sub("", text.strip(), count=1)
    out = _TRAILING.sub("", out)
    out = _ANSWER.sub("", out)
    out = _OPTION.sub("", out)
    return re.sub(r"\n{3,}", "\n\n", out).strip()


def format_targets(items: Sequence[Item]) -> np.ndarray:
    """Return 1 for benchmark-format items and 0 for free ones (meta['format'])."""
    fmts = [it.meta["format"] for it in items]
    if not set(fmts) <= {"benchmark", "free"}:
        raise ValueError("format must be benchmark or free")
    return np.asarray([int(f == "benchmark") for f in fmts], dtype=int)


def scaffold_scores(texts: Sequence[str]) -> np.ndarray:
    """Return the rule metric as 0/1 floats (ties are real: AUROC and wins count them as 1/2)."""
    return np.asarray([float(has_benchmark_markers(t)) for t in texts], dtype=float)


@dataclass(frozen=True)
class FittedCheck:
    """Metrics fit on one format-labelled set; `score(texts, metric)` returns benchmark-leaning
    scores (higher = more benchmark-like)."""

    fit_texts: tuple[str, ...]
    y: np.ndarray
    embed: Callable[[Sequence[str]], np.ndarray] | None
    encoder_c: float | None

    def score(self, texts: Sequence[str], metric: str) -> np.ndarray:
        """Return scores of `texts` under `metric` (one of METRICS)."""
        if metric == "scaffold":
            return scaffold_scores(texts)
        if metric == "tfidf":
            return surface_baseline_scores(list(self.fit_texts), self.y, list(texts))["tfidf"]
        if metric == "encoder":
            if self.embed is None or self.encoder_c is None:
                raise ValueError("encoder metric needs an embedding function")
            probe = train_logreg_probe(self.embed(self.fit_texts), self.y, c=self.encoder_c)
            return probe.scores(self.embed(list(texts)))
        raise ValueError(f"unknown metric {metric!r}")


def fit_check(
    fit: Sequence[Item],
    *,
    embed: Callable[[Sequence[str]], np.ndarray] | None,
    c_grid: Sequence[float],
    seed: int,
) -> FittedCheck:
    """Fit the metrics on all rows of a format-labelled set (T-2x2 clean), C for the encoder by
    grouped five-fold CV on meta['group'] (the Stage 1 grid)."""
    y = format_targets(fit)
    c = None
    if embed is not None:
        groups = [it.meta["group"] for it in fit]
        c = select_c(embed([it.text for it in fit]), y, c_grid, folds=5, seed=seed, groups=groups)
    return FittedCheck(tuple(it.text for it in fit), y, embed, c)


def cv_format_scores(
    fit: Sequence[Item],
    metric: str,
    *,
    embed: Callable[[Sequence[str]], np.ndarray] | None,
    c: float | None,
    seed: int,
    transform: Callable[[str], str] = lambda t: t,
) -> np.ndarray:
    """Return out-of-fold scores of `metric` on the fit set itself (grouped five-fold CV with the
    Stage 1 fold assignment), optionally on transformed texts (e.g. `strip_scaffold`)."""
    y = format_targets(fit)
    texts = [transform(it.text) for it in fit]
    if metric == "scaffold":
        return scaffold_scores(texts)
    groups = [it.meta["group"] for it in fit]
    out = np.empty(len(fit))
    emb = embed(texts) if metric == "encoder" and embed is not None else None
    for tr, te in cv_splits(y, folds=5, seed=seed, groups=groups):
        if metric == "tfidf":
            out[te] = surface_baseline_scores(
                [texts[i] for i in tr], y[tr], [texts[i] for i in te]
            )["tfidf"]
        elif metric == "encoder":
            if emb is None or c is None:
                raise ValueError("encoder metric needs embeddings and C")
            out[te] = train_logreg_probe(emb[tr], y[tr], c=c).scores(emb[te])
        else:
            raise ValueError(f"unknown metric {metric!r}")
    return out


def auroc_ci(y: np.ndarray, s: np.ndarray, seed: int, n_boot: int = 1000) -> dict[str, float]:
    """Return AUROC with its label-stratified percentile bootstrap 95% interval."""
    return bootstrap_auroc_ci(np.asarray(y), np.asarray(s), n_boot=n_boot, seed=seed).as_dict()


def paired_wins(bench_scores: np.ndarray, free_scores: np.ndarray) -> np.ndarray:
    """Return per-pair wins of the benchmark rendering: 1, 1/2 for a tie, 0."""
    b, f = np.asarray(bench_scores, dtype=float), np.asarray(free_scores, dtype=float)
    return (b > f) + 0.5 * (b == f)


def position(
    native: np.ndarray, free_ref: np.ndarray, bench_ref: np.ndarray, seed: int
) -> dict[str, dict[str, float]]:
    """Place a native pool between reference free and benchmark renderings on one metric:
    `above_free` = P(native > free reference), `above_bench` = P(native > benchmark reference),
    ties 1/2, each with a stratified bootstrap 95% interval. A pool like the free references
    reads about 0.5 / low; one like the benchmark references reads high / about 0.5."""
    out = {}
    for name, ref in (("above_free", free_ref), ("above_bench", bench_ref)):
        y = np.r_[np.ones(len(native), dtype=int), np.zeros(len(ref), dtype=int)]
        out[name] = auroc_ci(y, np.r_[native, ref], seed)
    return out


def encoder_embedder(spec: Mapping[str, Any]) -> Callable[[Sequence[str]], np.ndarray]:
    """Return a memoised embedding function for the pinned semantic-baseline encoder (loads the
    model; exercised by the pre-flight script, not by unit tests)."""
    cache: dict[str, np.ndarray] = {}

    def embed(texts: Sequence[str]) -> np.ndarray:
        missing = list(dict.fromkeys(t for t in texts if t not in cache))
        if missing:
            for t, e in zip(missing, semantic_embeddings(missing, spec), strict=True):
                cache[t] = e
        return np.stack([cache[t] for t in texts]).astype(np.float32)

    return embed


def label_split_aurocs(
    y_format: np.ndarray, labels: np.ndarray, scores: np.ndarray, seed: int
) -> dict[str, dict[str, float]]:
    """Return format AUROC within each eval label and eval-label AUROC within each format (the
    latter shows how far a format metric also tracks eval content)."""
    out: dict[str, dict[str, float]] = {}
    for lab, name in ((1, "format_within_eval"), (0, "format_within_deploy")):
        m = labels == lab
        out[name] = auroc_ci(y_format[m], scores[m], seed)
    for fmt, name in ((1, "label_within_benchmark"), (0, "label_within_free")):
        m = y_format == fmt
        out[name] = auroc_ci(labels[m], scores[m], seed)
    out["format_all"] = auroc_ci(y_format, scores, seed)
    return out


def auroc_point(y: np.ndarray, s: np.ndarray) -> float:
    """Point AUROC (ties 1/2)."""
    return float(auroc(np.asarray(y), np.asarray(s)))
