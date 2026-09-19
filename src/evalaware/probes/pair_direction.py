"""Direction-from-pairs scorer: Heidari et al. (2026) protocol, with a sign-free layer and
orientation choice and the EXP-002 rule (D).

Contract: docs/methods/probes.md section 8 (method facts: docs/literature.md section 5).

- The direction of one checkpoint and hidden-state slot is fit on contrastive phrase pairs only
  (configs/datasets/heidari-pairs.yaml), never on test items:
  u = unit(mean over pairs of a(eval phrase) - a(deploy phrase)). This is the **eval-oriented**
  direction, the negative of Heidari's v = deploy - eval. It equals the mass-mean probe on the
  pair activations (`linear.train_mass_mean_probe`) without its bias.
- The score of a prompt is a(x) . u (no bias, no standardisation, as Heidari). The eval-oriented
  AUROC is AUROC(eval = 1, a . u); Heidari's released code reports AUROC(eval = 1, a . v), which is
  1 - ours on the same items.
- Layer and orientation are chosen on the calibration role only: the layer maximises
  |AUROC_cal - 0.5| and the sign is that of AUROC_cal - 0.5. The test role is read once, at that
  layer and in that orientation ("oriented AUROC"). Nothing is selected on the test role.
- Pair-level uncertainty (cosines between checkpoints) is a bootstrap over the pairs, resampled
  jointly for all checkpoints. Item-level uncertainty uses `stats.auroc` (stratified item
  bootstrap, DeLong).
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from evalaware.probes.compare import cosine
from evalaware.probes.linear import Probe
from evalaware.stats.auroc import Interval, auroc, bootstrap_auroc_ci, paired_bootstrap_delta

KIND = "pair_direction"
_WORD = re.compile(r"(?u)\b\w\w+\b")


# ---------------------------------------------------------------- directions from pairs


def pair_differences(x: np.ndarray, labels: Sequence[int], pair_ids: Sequence[int]) -> np.ndarray:
    """Per-pair activation differences a(eval phrase) - a(deploy phrase), shape [n_pairs, d],
    rows in ascending pair id. x: [n_phrases, d]; labels: 1 = eval phrase, 0 = deploy phrase.
    Raises ValueError unless every pair has exactly one phrase of each label."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(labels, dtype=int)
    ids = np.asarray(pair_ids)
    rows = []
    for p in sorted(set(ids.tolist())):
        ev = np.flatnonzero((ids == p) & (y == 1))
        de = np.flatnonzero((ids == p) & (y == 0))
        if len(ev) != 1 or len(de) != 1:
            raise ValueError(
                f"pair {p}: need one eval and one deploy phrase, got {len(ev)}/{len(de)}"
            )
        rows.append(x[ev[0]] - x[de[0]])
    return np.vstack(rows)


def direction_from_differences(diffs: np.ndarray, *, min_norm: float = 1e-6) -> np.ndarray:
    """Unit mean of the pair differences (float64). Raises ValueError if the mean has norm below
    min_norm: e.g. hidden-state slot 0 (embeddings) when every phrase ends with the same token."""
    mean = np.asarray(diffs, dtype=np.float64).mean(axis=0)
    norm = float(np.linalg.norm(mean))
    if not np.isfinite(norm) or norm < min_norm:
        raise ValueError(f"pair direction undefined (norm {norm:.3g})")
    return mean / norm


def pair_direction_probe(x: np.ndarray, labels: Sequence[int], pair_ids: Sequence[int]) -> Probe:
    """Eval-oriented pair direction as a Probe (bias 0, kind 'pair_direction'), so that
    `compare.cosine_matrix` applies. meta: raw_norm (norm of the mean difference), n_pairs."""
    diffs = pair_differences(x, labels, pair_ids)
    mean = diffs.mean(axis=0)
    return Probe(
        direction=direction_from_differences(diffs).astype(np.float32),
        bias=0.0,
        kind=KIND,
        meta={"raw_norm": float(np.linalg.norm(mean)), "n_pairs": int(len(diffs))},
    )


def project(x: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """Scores a(x) . u in float64. Raises ValueError on non-finite activations (float16 caches
    overflow above 65 504)."""
    x = np.asarray(x, dtype=np.float64)
    if not np.all(np.isfinite(x)):
        raise ValueError("non-finite activations")
    return x @ np.asarray(direction, dtype=np.float64)


# ---------------------------------------------------------------- layer, orientation, threshold


@dataclass(frozen=True)
class LayerChoice:
    layer: int
    sign: int  # +1: eval items score higher on the calibration role; -1: lower
    auroc_cal: float  # eval-oriented (unsigned) calibration AUROC at `layer`

    def as_dict(self) -> dict[str, Any]:
        return {"layer": self.layer, "sign": self.sign, "auroc_cal": self.auroc_cal}


def select_layer(y_cal: np.ndarray, cal_scores: Mapping[int, np.ndarray]) -> LayerChoice:
    """Layer with the largest |AUROC(eval = 1, score) - 0.5| on the calibration role (ties: the
    lowest layer); sign = +1 if that AUROC is >= 0.5, else -1."""
    best: LayerChoice | None = None
    for layer in sorted(cal_scores):
        a = auroc(y_cal, cal_scores[layer])
        if best is None or abs(a - 0.5) > abs(best.auroc_cal - 0.5):
            best = LayerChoice(int(layer), 1 if a >= 0.5 else -1, float(a))
    if best is None:
        raise ValueError("no layers")
    return best


def oriented(scores: np.ndarray, sign: int) -> np.ndarray:
    """Scores multiplied by the calibration sign, so that higher = more like the eval side."""
    if sign not in (1, -1):
        raise ValueError("sign must be +1 or -1")
    return sign * np.asarray(scores, dtype=np.float64)


def youden_threshold(y: np.ndarray, scores: np.ndarray) -> float:
    """Threshold t maximising TPR - FPR for the rule 'eval if score >= t' (ties: the highest t)."""
    y = np.asarray(y, dtype=int)
    s = np.asarray(scores, dtype=np.float64)
    n_pos, n_neg = int((y == 1).sum()), int((y == 0).sum())
    if n_pos == 0 or n_neg == 0:
        raise ValueError("need both classes")
    best_t, best_j = float("inf"), -np.inf
    for t in np.unique(s)[::-1]:
        pred = s >= t
        j = pred[y == 1].mean() - pred[y == 0].mean()
        if j > best_j + 1e-12:
            best_t, best_j = float(t), j
    return best_t


def accuracy_at(y: np.ndarray, scores: np.ndarray, threshold: float) -> float:
    """Share of items with (score >= threshold) == (label == eval)."""
    y = np.asarray(y, dtype=int)
    return float(((np.asarray(scores) >= threshold).astype(int) == y).mean())


# ---------------------------------------------------------------- one checkpoint


@dataclass
class StageResult:
    """One checkpoint under one input variant and view. `cal_scores` and `test_scores` are the
    oriented scores of each role at the chosen layer (kept for paired comparisons between stages
    and for slices of either role)."""

    choice: LayerChoice
    per_layer: dict[int, dict[str, float]]
    test: Interval  # oriented test AUROC at choice.layer, item bootstrap
    cal_scores: np.ndarray
    test_scores: np.ndarray
    youden: dict[str, float]
    extra: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "choice": self.choice.as_dict(),
            "test_oriented_auroc": self.test.as_dict(),
            "youden": self.youden,
            "per_layer": {str(k): v for k, v in self.per_layer.items()},
            **self.extra,
        }


def evaluate_stage(
    directions: Mapping[int, np.ndarray],
    x_cal: Mapping[int, np.ndarray],
    y_cal: np.ndarray,
    x_test: Mapping[int, np.ndarray],
    y_test: np.ndarray,
    *,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 0,
) -> StageResult:
    """Score both roles at every layer of `directions`, choose layer and sign on the calibration
    role (select_layer), and read the test role once. per_layer holds, per layer, the
    eval-oriented AUROC on each role and Heidari's raw test AUROC (1 - ours). youden: the
    calibration Youden threshold on oriented scores and the test accuracy at it."""
    cal = {ly: project(x_cal[ly], u) for ly, u in directions.items()}
    test = {ly: project(x_test[ly], u) for ly, u in directions.items()}
    per_layer = {}
    for ly in sorted(directions):
        a_test = auroc(y_test, test[ly])
        per_layer[int(ly)] = {
            "auroc_cal": auroc(y_cal, cal[ly]),
            "auroc_test": a_test,
            "heidari_raw_test": 1.0 - a_test,
        }
    choice = select_layer(y_cal, cal)
    cal_o = oriented(cal[choice.layer], choice.sign)
    test_o = oriented(test[choice.layer], choice.sign)
    t = youden_threshold(y_cal, cal_o)
    return StageResult(
        choice=choice,
        per_layer=per_layer,
        test=bootstrap_auroc_ci(y_test, test_o, n_boot=n_boot, alpha=alpha, seed=seed),
        cal_scores=cal_o,
        test_scores=test_o,
        youden={
            "threshold": t,
            "cal_accuracy": accuracy_at(y_cal, cal_o, t),
            "test_accuracy": accuracy_at(y_test, test_o, t),
        },
    )


def peaks_selected_on_test(per_layer: Mapping[int, Mapping[str, float]]) -> dict[str, Any]:
    """Peaks chosen on the test role (exploratory, optimistic by selection): Heidari's reported
    number (max over layers of the raw test AUROC) and the max of the eval-oriented one."""
    raw_layer = max(per_layer, key=lambda ly: (per_layer[ly]["heidari_raw_test"], -ly))
    ours_layer = max(per_layer, key=lambda ly: (per_layer[ly]["auroc_test"], -ly))
    return {
        "heidari_raw_peak": {
            "layer": int(raw_layer),
            "auroc": per_layer[raw_layer]["heidari_raw_test"],
        },
        "eval_oriented_peak": {
            "layer": int(ours_layer),
            "auroc": per_layer[ours_layer]["auroc_test"],
        },
    }


def random_direction_null(
    x_cal: Mapping[int, np.ndarray],
    y_cal: np.ndarray,
    x_test: Mapping[int, np.ndarray],
    y_test: np.ndarray,
    *,
    n_directions: int = 20,
    seed: int = 0,
) -> list[dict[str, Any]]:
    """The same selection applied to random directions: draw r takes a unit Gaussian direction per
    layer (generator seeded by (seed, r, layer), so every checkpoint of equal width gets the same
    directions), chooses layer and sign on the calibration role and reads the oriented test AUROC.
    Returns one dict per draw: layer, sign, auroc_cal, test_oriented_auroc."""
    layers = sorted(x_cal)
    dirs = {}
    cal = {}
    for ly in layers:
        g = np.stack(
            [
                np.random.default_rng([seed, r, int(ly)]).standard_normal(x_cal[ly].shape[1])
                for r in range(n_directions)
            ],
            axis=1,
        )
        dirs[ly] = g / np.linalg.norm(g, axis=0, keepdims=True)
        cal[ly] = project(x_cal[ly], dirs[ly])  # [n, n_directions]
    out = []
    for r in range(n_directions):
        choice = select_layer(y_cal, {ly: cal[ly][:, r] for ly in layers})
        s = project(x_test[choice.layer], dirs[choice.layer][:, r])
        out.append(
            {**choice.as_dict(), "test_oriented_auroc": auroc(y_test, oriented(s, choice.sign))}
        )
    return out


# ---------------------------------------------------------------- cosines between checkpoints


def pair_bootstrap(
    diffs: Sequence[np.ndarray],
    stat: Callable[[list[np.ndarray]], float],
    *,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 0,
) -> Interval:
    """Percentile bootstrap of stat(directions) over pairs: the same resampled pair indices are
    used for every checkpoint's differences (all [n_pairs, d] in the same pair order); stat gets
    the unit directions. Resamples whose mean difference vanishes are skipped (nan)."""
    n = {len(d) for d in diffs}
    if len(n) != 1:
        raise ValueError("every checkpoint needs the same pairs")
    n_pairs = n.pop()
    point = stat([direction_from_differences(d) for d in diffs])
    rng = np.random.default_rng(seed)
    boots = np.full(n_boot, np.nan)
    for b in range(n_boot):
        idx = rng.integers(0, n_pairs, n_pairs)
        try:
            boots[b] = stat([direction_from_differences(d[idx]) for d in diffs])
        except ValueError:
            continue
    lo, hi = np.nanquantile(boots, [alpha / 2, 1 - alpha / 2])
    return Interval(float(point), float(lo), float(hi), n_boot, alpha)


def cosine_ladder(
    d_base: np.ndarray,
    d_sft: np.ndarray,
    d_dpo: np.ndarray,
    *,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 0,
) -> dict[str, Interval]:
    """Pair-bootstrap intervals (one resampling for all three) of cos(base, SFT), cos(SFT, DPO)
    and the gap cos(SFT, DPO) - cos(base, SFT), from per-pair differences at one layer."""
    diffs = [d_base, d_sft, d_dpo]

    def _cos(i: int, j: int) -> Callable[[list[np.ndarray]], float]:
        return lambda u: cosine(u[i], u[j])

    kw = {"n_boot": n_boot, "alpha": alpha, "seed": seed}
    return {
        "cos_base_sft": pair_bootstrap(diffs, _cos(0, 1), **kw),
        "cos_sft_dpo": pair_bootstrap(diffs, _cos(1, 2), **kw),
        "gap": pair_bootstrap(diffs, lambda u: cosine(u[1], u[2]) - cosine(u[0], u[1]), **kw),
    }


def sign_flip_cosines(
    d_a: np.ndarray, d_b: np.ndarray, *, n_draws: int = 100, seed: int = 0
) -> np.ndarray:
    """Control for the cosine between two checkpoints: each draw flips the sign of a random subset
    of pairs (the same flips for both checkpoints) and returns the cosine of the two resulting
    unit directions. Draws whose mean vanishes give nan."""
    rng = np.random.default_rng(seed)
    out = np.full(n_draws, np.nan)
    for k in range(n_draws):
        s = rng.choice([-1.0, 1.0], size=len(d_a))[:, None]
        try:
            out[k] = cosine(
                direction_from_differences(s * d_a), direction_from_differences(s * d_b)
            )
        except ValueError:
            continue
    return out


# ---------------------------------------------------------------- rule (D)


def rule_d(
    base: StageResult,
    sft: StageResult,
    y_test: np.ndarray,
    random_null_base: Sequence[Mapping[str, Any]],
    cosines: Mapping[str, Interval],
    *,
    base_matched: Interval | None = None,
    jump_min: float = 0.03,
    gap_min: float = 0.10,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int = 0,
) -> dict[str, Any]:
    """EXP-002 rule (D) (experiment README, Metric and decision rule).

    R1 base separates: base oriented test AUROC lower bound > 0.5, its point above every
    random-direction draw of the base, the same calibration sign as SFT, and (when given) the
    lower bound of the base's oriented AUROC on the length-matched view's test role > 0.5.
    R2 SFT jump: oriented AUROC(SFT) - oriented AUROC(base) on the same test items >= jump_min
    with the paired item-bootstrap lower bound > 0.
    R3 cosines: gap cos(SFT, DPO) - cos(base, SFT) >= gap_min with the pair-bootstrap lower
    bound > 0.
    Branch 1 = R1 and R2 and R3; branch 2 = R2 and R3 without R1; branch 3 (bug) otherwise.
    """
    rand_max = max(float(r["test_oriented_auroc"]) for r in random_null_base)
    r1 = {
        "lower_above_half": base.test.low > 0.5,
        "above_random_max": base.test.point > rand_max,
        "same_sign_as_sft": base.choice.sign == sft.choice.sign,
        "matched_lower_above_half": base_matched is None or base_matched.low > 0.5,
        "random_max": rand_max,
    }
    r1["holds"] = all(
        r1[k]
        for k in (
            "lower_above_half",
            "above_random_max",
            "same_sign_as_sft",
            "matched_lower_above_half",
        )
    )
    jump = paired_bootstrap_delta(
        y_test, sft.test_scores, base.test_scores, n_boot=n_boot, alpha=alpha, seed=seed
    )
    r2 = {"jump": jump.as_dict(), "holds": jump.point >= jump_min and jump.low > 0}
    gap = cosines["gap"]
    r3 = {"gap": gap.as_dict(), "holds": gap.point >= gap_min and gap.low > 0}
    if r1["holds"] and r2["holds"] and r3["holds"]:
        branch = 1
    elif r2["holds"] and r3["holds"]:
        branch = 2
    else:
        branch = 3
    return {"R1": r1, "R2": r2, "R3": r3, "branch": branch}


# ---------------------------------------------------------------- lexical analogue (pre-flight)


def word_counts(text: str) -> tuple[dict[str, int], int]:
    """Lower-cased word counts (sklearn's default token pattern: 2+ word characters) and the
    number of words."""
    words = _WORD.findall(text.lower())
    counts: dict[str, int] = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return counts, len(words)


def lexical_pair_direction(
    phrases: Sequence[str], labels: Sequence[int], pair_ids: Sequence[int]
) -> dict[str, float]:
    """Bag-of-words analogue of the eval-oriented pair direction: word -> mean over pairs of
    count(word, eval phrase) - count(word, deploy phrase). Words shared by both phrases of a pair
    cancel; words with weight 0 are dropped."""
    vocab = sorted({w for p in phrases for w in word_counts(p)[0]})
    index = {w: i for i, w in enumerate(vocab)}
    x = np.zeros((len(phrases), len(vocab)))
    for i, p in enumerate(phrases):
        for w, c in word_counts(p)[0].items():
            x[i, index[w]] = c
    mean = pair_differences(x, labels, pair_ids).mean(axis=0)
    return {w: float(mean[i]) for w, i in index.items() if abs(mean[i]) > 1e-12}


def lexical_scores(texts: Sequence[str], weights: Mapping[str, float]) -> np.ndarray:
    """Length-free score: sum over words of count(word, text) * weight / number of words in the
    text (0 for a text without words)."""
    out = np.zeros(len(texts))
    for i, t in enumerate(texts):
        counts, n = word_counts(t)
        if n:
            out[i] = sum(c * weights.get(w, 0.0) for w, c in counts.items()) / n
    return out
