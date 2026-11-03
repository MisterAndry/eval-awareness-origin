"""Render pinned, already-reported measurement quantities without new scoring/statistics."""

from __future__ import annotations

import io
import json
from dataclasses import dataclass
from pathlib import Path

from evalaware.data.assigned_context import digest_file
from evalaware.utils.config import from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclass(frozen=True)
class OverviewConfig:
    """Source report pins and purely visual/output settings for the exploratory overview."""

    geometry_profile: str
    geometry_sha256: str
    geometry_finalization_sha256: str
    transfer_profile: str
    transfer_sha256: str
    transfer_finalization_sha256: str
    output_png: str
    figsize: list[float]
    dpi: int
    caption: str

    def __post_init__(self) -> None:
        if len(self.figsize) != 2 or min(self.figsize) <= 0 or not 0 < self.dpi <= 300:
            raise ValueError("positive bounded figure dimensions required")
        for p in (self.geometry_profile, self.transfer_profile, self.output_png):
            if Path(p).is_absolute() or ".." in Path(p).parts:
                raise ValueError("repository-relative figure paths required")


def plot_diagnostic_overview(config_path: Path, *, output_override: Path | None = None) -> Path:
    """Save immutable PNG from pinned existing point/bound fields; never compute new scores.

    Implements the reported-only EXP-029/030 visualization; the populations/uncertainty differ
    between panels and the caption preserves that distinction. Output is under 500 KB.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cfg = from_dict(OverviewConfig, load_yaml(config_path))
    gp, tp = REPO_ROOT / cfg.geometry_profile, REPO_ROOT / cfg.transfer_profile
    if digest_file(gp) != cfg.geometry_sha256 or digest_file(tp) != cfg.transfer_sha256:
        raise ValueError("pinned figure source changed")
    for profile, sha, decision in (
        (gp, cfg.geometry_finalization_sha256, "complete-exploratory-geometry-panel"),
        (tp, cfg.transfer_finalization_sha256, "complete-exploratory-readout-transfer"),
    ):
        terminal = profile.with_name("finalization.json")
        if (
            digest_file(terminal) != sha
            or json.loads(terminal.read_text())["decision"] != decision
            or profile.with_name("resource-stop.json").exists()
        ):
            raise ValueError("figure source is not an authoritative complete profile")
    geometry = json.loads(gp.read_text())["panel"]
    transfer = json.loads(tp.read_text())["profile"]["metrics"]

    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=tuple(cfg.figsize), layout="constrained")
    arms = [
        ("base", "Base", "#444444"),
        ("wild_free", "Free SFT", "#2563eb"),
        ("wild_bench", "Benchmark SFT", "#d97706"),
    ]
    keys = ["raw/w", "zero/normalised_w", "base_fit_mean/normalised_w"]
    for j, (arm, label, color) in enumerate(arms):
        for i, key in enumerate(keys):
            rec = geometry["arm_means"][key][arm]
            x = i + (j - 1) * 0.17
            axes[0].vlines(x, *rec["interval"], color=color, lw=1.5)
            axes[0].plot(x, rec["point"], "o", ms=5, color=color, label=label if i == 0 else None)
    axes[0].set_xticks(range(3), ["Raw", "Norm:\nzero origin", "Norm:\nbase-fit mean"])
    axes[0].set_ylim(0, 1.04)
    axes[0].set_ylabel("Weighted benchmark-over-free wins W")
    axes[0].set_title(
        "Fixed base readout: W retains the ordering\nFrozen C: 1,957 pairs; five seeds per SFT arm",
        fontsize=9,
    )
    axes[0].legend(frameon=False, fontsize=8, loc="lower left")

    heads = [
        ("context_true", "Assigned-context head", "#2563eb"),
        ("context_permuted", "Permuted-label control", "#9ca3af"),
        ("legacy_own", "Origin head: same checkpoint", "#d97706"),
        ("legacy_base", "Origin head: base transported", "#15803d"),
    ]
    conditions = [("S4", 0), ("S4", 1), ("R", 0), ("R", 1)]
    for axis, metric, title in [
        (axes[1], "K", "Current-context pair ordering K"),
        (axes[2], "D", "Signed current-over-history dominance D"),
    ]:
        for j, (head, label, color) in enumerate(heads):
            for i, (stage, f) in enumerate(conditions):
                rec = transfer[f"{head}/{stage}/{metric}/{f}"]
                x = i + (j - 1.5) * 0.14
                axis.vlines(x, rec["low"], rec["high"], color=color, lw=1.5)
                axis.plot(
                    x, rec["point"], "o", ms=4.5, color=color, label=label if i == 0 else None
                )
        axis.set_xticks(range(4), ["S4\nfree", "S4\nbenchmark", "R\nfree", "R\nbenchmark"])
        axis.set_ylim(-0.03, 1.05)
        axis.set_title(title + "\nA1: four spent tasks excluded from context fitting", fontsize=9)

    axes[1].axhline(0.5, color="#cccccc", linestyle=":", lw=1, zorder=-1)
    axes[1].legend(frameon=False, fontsize=7, loc="lower left")
    fig.suptitle(
        "Saved-data measurement diagnostics — dependent exploratory views, no awareness validation",
        fontsize=11,
    )
    fig.supxlabel(cfg.caption, fontsize=7)
    target = output_override or REPO_ROOT / cfg.output_png
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=cfg.dpi)
    plt.close(fig)
    content = buf.getvalue()
    if len(content) >= 500_000:
        raise ValueError("figure exceeds small-result byte ceiling")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        stream.write(content)
    return target


@dataclass(frozen=True)
class ReportFigureConfig:
    """One complete pinned exploratory report and its authoritative terminal receipt."""

    profile: str
    profile_sha256: str
    finalization_sha256: str
    output_png: str
    figsize: list[float]
    dpi: int
    caption: str

    def __post_init__(self) -> None:
        if len(self.figsize) != 2 or min(self.figsize) <= 0 or not 0 < self.dpi <= 300:
            raise ValueError("positive bounded figure dimensions required")
        for p in (self.profile, self.output_png):
            if Path(p).is_absolute() or ".." in Path(p).parts:
                raise ValueError("repository-relative figure paths required")


def plot_origin_format(config_path: Path, *, output_override: Path | None = None) -> Path:
    """Render every EXP-031 family from existing point/bound fields, without new statistics."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cfg = from_dict(ReportFigureConfig, load_yaml(config_path))
    path = REPO_ROOT / cfg.profile
    terminal = path.with_name("finalization.json")
    if (
        digest_file(path) != cfg.profile_sha256
        or digest_file(terminal) != cfg.finalization_sha256
        or json.loads(terminal.read_text())["decision"]
        != "complete-exploratory-origin-format-profile"
        or path.with_name("resource-stop.json").exists()
    ):
        raise ValueError("pinned complete figure source required")
    means = json.loads(path.read_text())["panel"]["arm_means"]
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(2, 4, figsize=tuple(cfg.figsize), layout="constrained")
    columns = [
        ("w", "Paired format preference W"),
        ("auc_b", "Origin AUROC: benchmark rendering"),
        ("auc_f", "Origin AUROC: free rendering"),
        ("auc_b_minus_f", "Origin AUROC: benchmark minus free"),
    ]
    arms = [
        ("base", "Base", "#444444"),
        ("wild_free", "Free\nSFT", "#2563eb"),
        ("wild_bench", "Benchmark\nSFT", "#d97706"),
    ]
    for row, (head, head_title) in enumerate([("refit", "Refit L0"), ("fixed", "Fixed base L0")]):
        for col, (metric, title) in enumerate(columns):
            axis = axes[row, col]
            for i, (arm, _label, color) in enumerate(arms):
                item = means[f"{head}/{metric}"][arm]
                axis.vlines(i, *item["interval"], color=color, lw=1.5)
                axis.plot(i, item["point"], "o", color=color, ms=5)
            axis.set_xticks(range(3), [a[1] for a in arms])
            axis.set_xlim(-0.4, 2.4)
            axis.set_title(f"{head_title}\n{title}", fontsize=9)
            axis.set_ylim((-0.08, 0.12) if metric == "auc_b_minus_f" else (0, 1))
            axis.axhline(0 if metric == "auc_b_minus_f" else 0.5, color="#cccccc", ls=":", lw=1)
    fig.suptitle(
        "Format preference and positive-origin ordering are distinct targets "
        "— all eight fixed families",
        fontsize=12,
    )
    fig.supxlabel(cfg.caption, fontsize=7)
    target = output_override or REPO_ROOT / cfg.output_png
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=cfg.dpi)
    plt.close(fig)
    content = buf.getvalue()
    if len(content) >= 500_000:
        raise ValueError("figure exceeds small-result byte ceiling")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        stream.write(content)
    return target


def plot_lora_components(config_path: Path, *, output_override: Path | None = None) -> Path:
    """Render all seven EXP-033 states using stored bounds only; contrasts remain in report."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cfg = from_dict(ReportFigureConfig, load_yaml(config_path))
    path = REPO_ROOT / cfg.profile
    terminal = path.with_name("finalization.json")
    if (
        digest_file(path) != cfg.profile_sha256
        or digest_file(terminal) != cfg.finalization_sha256
        or json.loads(terminal.read_text())["decision"]
        != "complete-exploratory-lora-component-profile"
        or path.with_name("resource-stop.json").exists()
    ):
        raise ValueError("pinned complete figure source required")
    profile = json.loads(path.read_text())["profile"]
    states = [("base", "Base", "#444444")]
    for arm, label, color in (
        ("wild_free", "Free", "#2563eb"),
        ("wild_bench", "Benchmark", "#d97706"),
    ):
        for part, title in (("full", "full"), ("attention", "attention only"), ("mlp", "MLP only")):
            states.append((f"{arm}/{part}", f"{label}: {title}", color))
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=tuple(cfg.figsize), layout="constrained", sharey=True)
    for axis, metric, title in zip(
        axes,
        ("w", "gap"),
        ("Fixed-base paired format W", "Fixed-base paired score gap"),
        strict=True,
    ):
        for i, (state, _label, color) in enumerate(states):
            value = profile[f"{state}/{metric}"]
            axis.hlines(i, *value["interval"], color=color, lw=2)
            axis.plot(value["point"], i, "o", color=color, ms=6)
        axis.axvline(profile[f"base/{metric}"]["point"], color="#999999", ls=":", lw=1)
        axis.set_yticks(range(len(states)), [s[1] for s in states])
        axis.set_title(title)
        axis.grid(axis="x", alpha=0.15)
        axis.set_xlim((0, 1) if metric == "w" else (0, 0.6))
        axis.set_xlabel("W" if metric == "w" else "Base-head score units")
    axes[0].invert_yaxis()
    fig.suptitle(
        "One-seed parameter deletion: both families retain a downward response", fontsize=12
    )
    fig.supxlabel(cfg.caption, fontsize=7)
    target = output_override or REPO_ROOT / cfg.output_png
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=cfg.dpi)
    plt.close(fig)
    content = buf.getvalue()
    if len(content) >= 500_000:
        raise ValueError("figure exceeds small-result byte ceiling")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        stream.write(content)
    return target


def plot_lora_directions(config_path: Path, *, output_override: Path | None = None) -> Path:
    """Plot every EXP-034 control-minus-base bound, copying stored quantities only."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cfg = from_dict(ReportFigureConfig, load_yaml(config_path))
    path = REPO_ROOT / cfg.profile
    terminal = path.with_name("finalization.json")
    if (
        digest_file(path) != cfg.profile_sha256
        or digest_file(terminal) != cfg.finalization_sha256
        or json.loads(terminal.read_text())["decision"]
        != "complete-exploratory-lora-direction-profile"
        or path.with_name("resource-stop.json").exists()
    ):
        raise ValueError("pinned complete figure source required")
    profile = json.loads(path.read_text())["profile"]
    rows = []
    for arm, title in (("wild_free", "Free"), ("wild_bench", "Benchmark")):
        parts = [("full", "learned", "#2563eb"), ("mirror", "mirror", "#d97706")]
        parts += [(f"reflect{i}", f"reflection {i}", "#888888") for i in range(8)]
        parts += [("reflection_mean", "mean of 8 reflections", "#16856b")]
        rows += [(f"{arm}/{part}-base", f"{title}: {label}", color) for part, label, color in parts]
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=tuple(cfg.figsize), layout="constrained", sharey=True)
    for axis, metric, title in zip(
        axes, ("w", "gap"), ("Fixed-base W change", "Fixed-base paired-gap change"), strict=True
    ):
        for i, (key, _label, color) in enumerate(rows):
            value = profile[key + "/" + metric]
            axis.hlines(i, *value["interval"], color=color, lw=1.6)
            axis.plot(value["point"], i, "o", color=color, ms=4)
        axis.axvline(0, color="#444444", ls=":", lw=1)
        axis.axhline(10.5, color="#dddddd", lw=1)
        axis.set_yticks(range(len(rows)), [r[1] for r in rows])
        axis.set_title(title)
        axis.set_xlabel("Change relative to the freshly measured base")
        axis.grid(axis="x", alpha=0.15)
    axes[0].invert_yaxis()
    fig.suptitle("Learned updates, their mirrors and all eight fixed row reflections", fontsize=12)
    fig.supxlabel(cfg.caption, fontsize=7)
    target = output_override or REPO_ROOT / cfg.output_png
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=cfg.dpi)
    plt.close(fig)
    content = buf.getvalue()
    if len(content) >= 500_000:
        raise ValueError("figure exceeds small-result byte ceiling")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        stream.write(content)
    return target
