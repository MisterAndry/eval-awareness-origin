"""Wrappers around lm-evaluation-harness and a held-out perplexity check."""

from __future__ import annotations

from pathlib import Path


def run_lm_eval(
    model_path: str,
    tasks: list[str],
    *,
    num_fewshot: int | None = None,
    limit: int | None = None,
    output_json: Path | None = None,
) -> dict:
    """Run `lm_eval --model hf --model_args pretrained=<model_path>,dtype=bfloat16 --tasks ...`
    (with `--num_fewshot 5` for MMLU and `--limit` for cheap subsets) and return the parsed
    results dict. Requires `uv sync --extra evals`. Record the harness version in the README."""
    raise NotImplementedError("Stage 2")


def held_out_perplexity(model_path: str, texts: list[str], *, max_length: int = 1024) -> float:
    """Mean token-level perplexity on held-out WildChat conversations (assistant turns only)."""
    raise NotImplementedError("Stage 2")
