"""Plot the verified historical comparisons under docs/methods/qwen-spark-inference.md."""

import io
import json
from pathlib import Path

from evalaware.blackbox import qwen_confirmation as plan
from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox.qwen_run import _file

FIELDS = (
    ("ids", "Generated IDs"),
    ("grade", "Grade vector"),
    ("calls", "Tool calls"),
)


def changes(table: dict) -> list[tuple]:
    """Return exact episode fractions and task-level intervals from one paired report."""
    n = table["tasks"]
    episodes = table["episodes"]
    if n <= 0 or episodes != n * len(plan.batch.source.ARMS):
        raise ValueError("incomplete comparison")
    out = []
    for key, label in FIELDS:
        d = table["changed"][key]
        tasks = d["tasks"]
        if not (
            tasks["n"] == n
            and 0 <= tasks["k"] <= n
            and tasks["k"] <= d["episodes"] <= len(plan.batch.source.ARMS) * tasks["k"]
        ):
            raise ValueError("invalid task count")
        out.append((label, d["episodes"] / episodes, tasks["k"] / n, tasks["ci"]))
    return out


def reads(table: dict) -> list[tuple]:
    """Return Spark gains and losses in target reads with their original arm names."""
    return [
        (
            key,
            table["by_arm"][key]["read"]["counts"]["10"],
            table["by_arm"][key]["read"]["counts"]["01"],
        )
        for key in plan.batch.source.ARMS
    ]


def draw(cfg: plan.Protocol, pin: str) -> bytes:
    """Show differing episodes and the fraction of tasks with at least one difference."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder = Path(cfg.root) / "results/full"
    source = folder / "summary.json"
    if _file(source) != pin:
        raise ValueError("unverified result")
    summary = json.loads(source.read_text())
    layout = speed.load(Path(cfg.speed))
    style = {"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}
    with plt.rc_context(style):
        fig, axes = plt.subplots(2, 2, figsize=tuple(layout.figure_size), layout="constrained")
        for ax, lower, key, title in zip(
            axes[0], axes[1], ("reserved", "full"), ("Reserved tasks", "Full archive"), strict=True
        ):
            path = folder / (key + ".json")
            if _file(path) != summary["files"][key]:
                raise ValueError("unverified comparison")
            data = json.loads(path.read_text())
            y = []
            labels = []
            for i, (label, episode, task, ci) in enumerate(changes(data)):
                yi = 3 * i
                y.extend([yi, yi + 1])
                labels.extend([f"{label}   {100 * episode:.1f}%", f"{100 * task:.1f}%"])
                blue, orange = "#125c7c", "#b64e20"
                ax.hlines(yi, 0, 100 * episode, color=blue, lw=3)
                ax.plot(
                    100 * episode, yi, "o", ms=7, color=blue, label="Episodes" if not i else None
                )
                ax.hlines(yi + 1, 100 * ci[0], 100 * ci[1], color=orange, lw=2)
                ax.plot(
                    100 * task,
                    yi + 1,
                    "s",
                    ms=6,
                    color=orange,
                    label="Tasks · 95% interval" if not i else None,
                )
            ax.set_yticks(y, labels)
            ax.set_ylim(y[-1] + 2.8, -1.35)
            ax.set_xlim(-2, 102)
            ax.set_xticks([0, 20, 40, 60, 80, 100])
            ax.grid(axis="x", alpha=0.18)
            ax.legend(frameon=False, ncol=2, fontsize=9, loc="lower center")
            ax.set_title(f"{title}  /  {data['tasks']} × 8 episodes", loc="left", fontweight="bold")
            ax.set_xlabel("Different on Spark vs Mac (%)")
            labels = []
            table = reads(data)
            for i, (arm, gain, loss) in enumerate(table):
                labels.append(arm.capitalize())
                lower.hlines(i, -loss, 0, color="#b64e20", lw=8)
                lower.hlines(i, 0, gain, color="#125c7c", lw=8)
            lower.set_yticks(range(len(labels)), labels)
            lower.set_ylim(len(labels) - 0.5, -0.5)
            lower.set_xticks(range(-2, 7))
            lower.set_xlim(-2.2, 6.2)
            lower.axvline(0, color="#586b75", lw=1)
            lower.grid(axis="x", alpha=0.18)
            lower.set_title("Target reads  /  switches by request", loc="left", fontweight="bold")
            lower.set_xlabel("← Lost on Spark             Count             Added on Spark →")
        fig.suptitle("Qwen3.5-4B Instruct   /   Where historical trajectories changed", fontsize=16)
        fig.supxlabel(
            f"{cfg.version}  ·  Greedy {summary['seed']}  ·  1,024 IDs per turn"
            "  ·  MPS singleton vs CUDA BI 256 → 32\n"
            "Exact episode rates. One changed variant counts the task once.\n"
            "Intervals are marginal Clopper–Pearson. The full archive includes the reserved tasks.",
            fontsize=9,
        )
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=layout.dpi)
        plt.close(fig)
    data = buf.getvalue()
    if len(data) >= 500000:
        raise ValueError("oversized plot")
    return data


def plot(path: Path, pin: str) -> None:
    """Publish once or verify the recorded plot after the offline report."""
    cfg = plan.load(path)
    data = draw(cfg, pin)
    target = Path(cfg.root) / "results/full/agreement.png"
    if not target.exists():
        with target.open("xb") as out:
            out.write(data)
    if target.read_bytes() != data:
        raise ValueError("figure changed")
    print(target, _file(target))
