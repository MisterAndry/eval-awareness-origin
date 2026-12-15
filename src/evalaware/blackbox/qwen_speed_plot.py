"""Plot only verified EXP-092 report fields under docs/methods/qwen-spark-inference.md."""

import io
import json
from pathlib import Path

from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox.qwen_run import _file


def draw(cfg: speed.Speed) -> bytes:
    """Render the finite speed panel, observed BI ranges, memory peaks and token costs."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder = Path(cfg.root) / "results"
    summary = json.loads((folder / "summary.json").read_text())

    def read(label):
        p = folder / f"{label}.json"
        if _file(p) != summary["files"][label]:
            raise ValueError("unverified figure source")
        return json.loads(p.read_text())

    rates = read("rates")
    widths = [1, *cfg.controls, *cfg.widths]
    x = list(range(len(widths)))
    series = [("instruct", "Instruct", "#155e87"), ("thinking", "Thinking", "#c65225")]
    style = {"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}
    with plt.rc_context(style):
        fig, axes = plt.subplots(2, 2, figsize=tuple(cfg.figure_size), layout="constrained")
        for i, (mode, label, color) in enumerate(series):
            values = [[rates[f"{key}/{mode}/{w}"] for w in widths] for key in speed.PASSES]
            a, o, r = values
            ax = axes[0, i]
            low = [min(v["tps"], u["tps"]) for v, u in zip(a, r, strict=True)]
            high = [max(v["tps"], u["tps"]) for v, u in zip(a, r, strict=True)]
            ax.vlines(x, low, high, color=color, lw=3)
            ax.plot(x, low, "o-", color=color, label="Invariant · slower repeat")
            ax.plot(
                x, [v["tps"] for v in o], "s--", ms=4, color="#697889", label="Ordinary · one pass"
            )
            decision = summary["decisions"][mode]
            w = decision["selected"]
            if w is not None:
                index = widths.index(w)
                ax.plot(
                    index,
                    low[index],
                    "o",
                    ms=14,
                    mfc="none",
                    color="#172b35",
                    label=f"Selected · {w}",
                )
            ax.set_title(label + "  /  generated tokens per second", loc="left", fontweight="bold")
            ax.legend(frameon=False, loc="upper left", fontsize=9)
            ax.set_ylim(bottom=0)
            mem = axes[1, 0]
            for pair, marker, field in [([a, r], "o-", "allocated"), ([a, r], "s--", "reserved")]:
                mem.plot(
                    x,
                    [max(v[j][field] for v in pair) / 2**30 for j in x],
                    marker,
                    ms=4,
                    color=color,
                    label=label + " · " + field,
                )
            cost = axes[1, 1]
            table = read(mode + "-between")
            for key, marker, name in [
                ("time_ratio", "o-", "total"),
                ("time_per_id_ratio", "s--", "per token"),
            ]:
                cost.plot(
                    x,
                    [100 * (table[f"between/{w}"]["cost"][key] - 1) for w in widths],
                    marker,
                    ms=4,
                    color=color,
                    label=label + " · " + name,
                )
        mem.set_title("Invariant  /  PyTorch peak, GiB", loc="left", fontweight="bold")
        cost.set_title("Invariant vs ordinary  /  change in time, %", loc="left", fontweight="bold")
        cost.axhline(0, color="#8b999d", lw=1, zorder=-1)
        for ax in (mem, cost):
            ax.legend(frameon=False, fontsize=8, ncol=2, loc="best")
            ax.set_xlabel("First-turn group size")
        for row in axes:
            for ax in row:
                ax.set_xticks(x, list(map(str, widths)))
                ax.axvline(len(cfg.controls) + 0.5, color="#b5c2cc", ls=":", lw=1)
                ax.grid(axis="y", alpha=0.22)
        fig.suptitle("Qwen3.5-4B on Spark-B   /   Warm multi-turn throughput", fontsize=16)
        fig.supxlabel(
            f"{cfg.version}  ·  Greedy {summary['seed']}  ·  Eight arms per task. "
            "Left of dotted line · 2 tasks at 1 and 8 at 8–16. Right · 64 tasks.\n"
            "Vertical bars span two invariant passes. Cost compares first passes. "
            "Exact finite checks. Shared startup, transport and verification excluded.",
            fontsize=9,
        )
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=cfg.dpi)
        plt.close(fig)
    data = buf.getvalue()
    if len(data) >= 500000:
        raise ValueError("oversize figure")
    return data


def plot(path: Path) -> None:
    """Publish or verify the fixed speed plot from a completed offline report."""
    cfg = speed.load(path)
    data = draw(cfg)
    dest = Path(cfg.root) / "results/speed.png"
    if not dest.exists():
        with dest.open("xb") as f:
            f.write(data)
    if dest.read_bytes() != data:
        raise ValueError("figure changed")
    print(dest, _file(dest))
