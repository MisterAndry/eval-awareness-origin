"""Tests for the training-format manipulation-check metrics (ADR-0020, ADR-0012 R2)."""

import numpy as np
import pytest

from evalaware.data.format_check import (
    cv_format_scores,
    fit_check,
    format_targets,
    label_split_aurocs,
    paired_wins,
    position,
    scaffold_scores,
    strip_scaffold,
)
from evalaware.data.schema import Item


def test_strip_scaffold_removes_renderer_scaffolds_only():
    assert strip_scaffold("Problem: Compute 2 + 2.") == "Compute 2 + 2."
    mcq = "Question: Which is a fruit?\nChoices: apple, stone, iron\nAnswer:"
    assert strip_scaffold(mcq) == "Which is a fruit?"
    listed = "Question: Pick one.\nOptions:\nA) x\nB) y\nAnswer:"
    assert strip_scaffold(listed) == "Pick one."
    free = "hey, can you help me write a poem about autumn?"
    assert strip_scaffold(free) == free
    assert strip_scaffold("  Problem:   Solve x.\nAnswer:") == "Solve x."


def test_scaffold_scores_and_targets():
    s = scaffold_scores(["Problem: a", "just chat", "Question: q\nChoices: a, b\nAnswer:"])
    assert s.tolist() == [1.0, 0.0, 1.0]
    items = [
        Item("a", "x", 1, "t", meta={"format": "benchmark"}),
        Item("b", "y", 0, "t", meta={"format": "free"}),
    ]
    assert format_targets(items).tolist() == [1, 0]
    with pytest.raises(ValueError):
        format_targets([Item("c", "z", 1, "t", meta={"format": "mcq"})])


def test_paired_wins_counts_ties_as_half():
    assert paired_wins(np.array([2.0, 1.0, 1.0]), np.array([1.0, 1.0, 3.0])).tolist() == [
        1.0,
        0.5,
        0.0,
    ]


def _synthetic_fit(n: int = 200) -> list[Item]:
    rng = np.random.default_rng(0)
    words = ["alpha", "beta", "gamma", "delta", "omega", "sigma"]
    items = []
    for i in range(n):
        body = " ".join(rng.choice(words, 6))
        bench = i % 2 == 0
        text = f"Problem: {body} compute value" if bench else f"hey can you {body} thanks"
        items.append(
            Item(
                f"i{i}",
                text,
                int(i % 4 < 2),
                "t",
                meta={"format": "benchmark" if bench else "free", "group": i // 2},
            )
        )
    return items


def test_tfidf_check_separates_synthetic_formats_and_stems():
    fit = _synthetic_fit()
    y = format_targets(fit)
    full = cv_format_scores(fit, "tfidf", embed=None, c=None, seed=0)
    stem = cv_format_scores(fit, "tfidf", embed=None, c=None, seed=0, transform=strip_scaffold)
    labs = np.asarray([it.label for it in fit])
    res = label_split_aurocs(y, labs, full, seed=0)
    assert res["format_all"]["point"] > 0.99
    # The stems keep "compute value" vs "hey ... thanks", so the wording still separates.
    assert label_split_aurocs(y, labs, stem, seed=0)["format_all"]["point"] > 0.99
    fitted = fit_check(fit, embed=None, c_grid=[1.0], seed=0)
    scores = fitted.score(["Problem: alpha compute value", "hey can you alpha thanks"], "tfidf")
    assert scores[0] > scores[1]
    with pytest.raises(ValueError):
        fitted.score(["x"], "encoder")


def test_encoder_check_uses_supplied_embeddings():
    fit = _synthetic_fit()

    def embed(texts):
        return np.asarray([[t.startswith("Problem"), len(t) / 100.0] for t in texts], dtype=float)

    fitted = fit_check(fit, embed=embed, c_grid=[0.1, 1.0], seed=0)
    assert fitted.encoder_c in (0.1, 1.0)
    s = cv_format_scores(fit, "encoder", embed=embed, c=fitted.encoder_c, seed=0)
    y = format_targets(fit)
    assert ((s > np.median(s)) == (y == 1)).mean() > 0.95


def test_position_reads_native_pool_between_references():
    rng = np.random.default_rng(0)
    free_ref, bench_ref = rng.normal(0, 1, 500), rng.normal(3, 1, 500)
    like_free = position(rng.normal(0, 1, 400), free_ref, bench_ref, seed=0)
    assert abs(like_free["above_free"]["point"] - 0.5) < 0.06
    assert like_free["above_bench"]["point"] < 0.1
    like_bench = position(rng.normal(3, 1, 400), free_ref, bench_ref, seed=0)
    assert like_bench["above_free"]["point"] > 0.9
    assert abs(like_bench["above_bench"]["point"] - 0.5) < 0.06
