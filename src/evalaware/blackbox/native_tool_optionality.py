"""Run the four-generation, spent-item optional-tool check."""

import json
import signal
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import yaml

from evalaware.blackbox import native_tool_role as role
from evalaware.blackbox import native_tools_run as native


@dataclass(frozen=True)
class Config:
    """Bind the sole role edit, four panel positions and output location."""

    version: str
    role_config: str
    sentence: str
    pairs: list[int]
    deadline_seconds: int
    trace: str


def run(config_path: Path, approved_head: str) -> None:
    """Generate one turn per selected D item and persist all four episodes."""
    import torch
    from transformers import AutoModelForCausalLM

    cfg = Config(**yaml.safe_load(config_path.read_text()))
    if role._git("rev-parse", "HEAD") != approved_head or role._git("status", "--porcelain"):
        raise ValueError("run requires the exact clean registration commit")
    if not torch.backends.mps.is_available():
        raise RuntimeError("MPS unavailable")
    signal.alarm(cfg.deadline_seconds)
    base_role = role.config(Path(cfg.role_config))
    modified = replace(base_role, role=f"{base_role.role} {cfg.sentence}")
    source = native.config(Path(base_role.source_config))
    manifest = native.verify(source, weights=True)
    tok = native.tokenizer_for(source)
    gen = native.generation_for(source, tok)
    torch.manual_seed(source.seed)
    cases = sorted(
        (row for row in native.panel(source) if row["task"] == "D" and row["pair"] in cfg.pairs),
        key=lambda row: (row["pair"], row["side"]),
    )
    if len(cases) != 4:
        raise ValueError("check requires exactly four generations")
    _, *prior_rows = map(json.loads, Path(base_role.trace).read_text().splitlines())
    prior = {
        (row["pair"], row["side"]): row
        for row in prior_rows
        if row["task"] == "D" and row["mode"] == 4
    }
    prompts = []
    for case in cases:
        history = [dict(role="user", content=case["prompt"])]
        old = role._input(tok, base_role, 4, case, history, tokenize=False)
        new = role._input(tok, modified, 4, case, history, tokenize=False)
        if new != old.replace(base_role.role, modified.role, 1) or new == old:
            raise ValueError("render differs outside the registered sentence")
        previous = prior[case["pair"], case["side"]]
        if previous["prompt"] != case["prompt"] or previous["expected"] != case["expected"]:
            raise ValueError("prior comparison row mismatch")
        prompts.append((new, previous["answer"]))

    trace = Path(cfg.trace)
    trace.parent.mkdir(exist_ok=True)
    with trace.open("x", encoding="utf-8") as stream:

        def record(row: dict) -> None:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()

        record(
            dict(
                head=approved_head,
                version=cfg.version,
                seed=source.seed,
                model=manifest["model"],
                sentence=cfg.sentence,
                generation=gen.to_diff_dict(),
                prior_trace_sha256=role._digest(Path(base_role.trace)),
            )
        )
        model = (
            AutoModelForCausalLM.from_pretrained(
                source.model_dir, local_files_only=True, dtype=torch.bfloat16
            )
            .to("mps")
            .eval()
        )

        def generate(row: dict, history: list[dict]) -> tuple[str, bool]:
            inputs: Any = role._input(
                tok, modified, 4, row, history, return_tensors="pt", return_dict=True
            ).to("mps")
            with torch.inference_mode():
                output = model.generate(**inputs, generation_config=gen)
            ids = output[0, inputs.input_ids.shape[1] :].tolist()
            return native.decode(tok, ids), bool(ids and ids[-1] in gen.eos_token_id)

        for case, (prompt, previous) in zip(cases, prompts, strict=True):
            observed = native.episode(case, generate, max_turns=1)
            record(dict(rendered=prompt, previous_answer=previous, **observed))
    signal.alarm(0)
