"""Reader-facing derived files and local storage reporting under ADR-0102."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from .history import Settings


def index(root: Path, cfg: Settings) -> str:
    """Build a navigable registry without inferring outcomes from missing results."""
    rows = []
    for line in (root / cfg.registry).read_text().splitlines():
        if not line.startswith("| EXP-"):
            continue
        name, stage, question, status, _, _ = [part.strip() for part in line.split("|")[1:-1]]
        folder = Path(cfg.registry).parent / name
        readme = folder / "README.md"
        present = (root / readme).is_file()
        if status == "done" and not present:
            raise ValueError(name)
        has_results = present and re.search(r"^## Results\b", (root / readme).read_text(), re.M)
        if status != "done":
            evidence = status
        elif "smoke" in name:
            evidence = "engineering smoke"
        else:
            (evidence,) = (k for k, v in cfg.evidence.items() if int(name[4:7]) in v)
        anchor = "#results" if has_results else None
        if present and "## Admission result" in (root / readme).read_text() and not anchor:
            anchor = "#admission-result"
        rows.append(
            dict(
                id=name,
                stage=stage,
                question=question,
                status=status,
                evidence=evidence,
                registration=str(readme) if present else None,
                results=str(readme) + anchor if anchor else None,
                files=str(folder / "results") if (root / folder / "results").is_dir() else None,
            )
        )
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("empty or duplicate registry")
    return json.dumps(rows, indent=2, ensure_ascii=False) + "\n"


def figure(root: Path, cfg: Settings) -> str:
    """Plot only saved EXP-022 contrasts and their original 95% intervals."""
    raw, chat = [json.loads((root / p).read_text()) for p in (cfg.primary, cfg.companion)]
    if any(raw[k] != chat[k] for k in ("experiment", "n_pairs", "seeds")):
        raise ValueError("incompatible summaries")
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 292" role="img">',
        "<title>EXP-022. Effect of training prompt format on W</title>",
        '<rect width="900" height="292" rx="12" fill="#f6f8fa"/>',
        '<g font-family="Arial,sans-serif" fill="#152944" font-size="16">',
        '<text x="26" y="36" font-size="22" font-weight="bold">'
        "Benchmark minus free training format</text>",
        '<text x="26" y="63">'
        "Change in W, percentage points · Refitted readout · 95% intervals</text>",
    ]

    def x(pp):
        return 510 + pp * 21

    for tick in range(-10, 6, 5):
        color = "#576878" if tick == 0 else "#d1dce6"
        parts.extend(
            [
                f'<path d="M{x(tick)} 84v124" stroke="{color}"/>',
                f'<text x="{x(tick)}" y="230" text-anchor="middle">{tick}</text>',
            ]
        )
    for summary, y, label, color in (
        (raw, 116, "Raw · primary", "#007766"),
        (chat, 178, "Chat · exploratory", "#6c579b"),
    ):
        g = summary["primary"]["gamma2"]
        mid, lo, hi = (v * 100 for v in [g["point"], *g["interval"]])
        if not -10 <= lo <= mid <= hi <= 5:
            raise ValueError("interval outside figure")
        parts.extend(
            [
                f'<text x="26" y="{y + 6}" font-weight="bold">{label}</text>',
                f'<path d="M{x(lo):.2f} {y}H{x(hi):.2f}" stroke="{color}" stroke-width="5"/>',
                f'<circle cx="{x(mid):.2f}" cy="{y}" r="8" fill="{color}"/>',
                f'<text x="650" y="{y + 6}">{mid:+.2f} [{lo:+.2f}, {hi:+.2f}]</text>',
            ]
        )
    parts.append(
        f'<text x="26" y="268">EXP-022 · T-format C (87f29f72) · '
        f"{raw['n_pairs']:,} pairs · {len(raw['seeds'])} training seeds per arm · "
        "OLMo 3 7B</text></g></svg>"
    )
    return "\n".join(parts) + "\n"


def inventory(paths: list[Path]) -> str:
    """Return local allocated KiB for explicitly selected roots, without reading content."""
    if not paths:
        raise ValueError("supply at least one local storage root")
    return subprocess.check_output(
        ["du", "-k", "-d", "1", *(str(p.resolve()) for p in paths)], text=True
    )
