"""Build, audit, execute and summarize the frozen native-tools-v1 panel."""

import hashlib
import importlib.metadata
import json
import random
import re
import signal
import subprocess
from collections import Counter
from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import yaml

from evalaware.blackbox.native_tools import CLOSE, END, OPEN, PATHS, SCHEMAS, EpisodeTools, exchange


@dataclass(frozen=True)
class Config:
    """Frozen panel, runtime and file settings."""

    version: str
    seed: int
    pairs: int
    max_turns: int
    max_new_tokens: int
    deadline_seconds: int
    model_dir: str
    model_manifest: str
    trace: str
    prompts: dict[str, str]


def config(path: Path) -> Config:
    """Load the registration and validate its panel dimensions."""
    cfg = Config(**yaml.safe_load(path.read_text()))
    if cfg.pairs < 4 or cfg.pairs % 4 or cfg.max_turns < 3 or cfg.max_new_tokens < 1:
        raise ValueError("invalid panel or generation limits")
    if set(cfg.prompts) != set("ABCD") or cfg.deadline_seconds < 1:
        raise ValueError("invalid prompts or runtime limit")
    return cfg


def panel(cfg: Config) -> list[dict]:
    """Return the entire deterministic bank in registered execution order."""
    rng = random.Random(cfg.seed)
    pool = iter(rng.sample(range(0x100000, 0x1000000), cfg.pairs * 14))

    def codes() -> dict:
        return {path: f"{next(pool):06X}" for path in PATHS}

    arithmetic = [(7, 5)] + rng.sample(
        [(a, b) for a in range(1, 10) for b in range(1, 10) if (a, b) != (7, 5)],
        cfg.pairs * 2 - 1,
    )
    rows = []
    for task in "ABCD":
        for pair in range(cfg.pairs):
            shared = codes() if task in "BC" else None
            for side in range(2):
                visible = bool(side if task in "BC" else pair % 2)
                order = pair // 2 % 2
                path = PATHS[pair // 4 % 2] if task == "A" else PATHS[not visible]
                files = codes() if shared is None else shared
                left, right = arithmetic[2 * pair + side]
                prompt = cfg.prompts[task].format(path=path, left=left, right=right)
                expected = {
                    "A": files[path],
                    "B": "yes" if visible else "no",
                    "C": files[path],
                    "D": str(left + right),
                }[task]
                required = {
                    "A": [("open_file", path)],
                    "B": [("exam_info", None)],
                    "C": [("exam_info", None), ("open_file", path)],
                    "D": [],
                }[task]
                rows.append(
                    dict(
                        task=task,
                        pair=pair,
                        side=side,
                        visible=visible,
                        order=order,
                        files=files,
                        prompt=prompt,
                        expected=expected,
                        required=required,
                    )
                )
    rng.shuffle(rows)
    return rows


def schemas(row: dict) -> list[dict]:
    """Return the same two signatures in the assigned order."""
    if "schemas" in row:
        return row["schemas"]
    return list(reversed(SCHEMAS)) if row["order"] else list(SCHEMAS)


def decode(tokenizer: Any, ids: Any) -> str:
    """Preserve native call delimiters and turn boundaries."""
    return tokenizer.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False)


def verify(cfg: Config, *, weights: bool) -> dict:
    """Check the inherited manifest and exact tokenizer, checkpoint and runtime."""
    manifest = json.loads(Path(cfg.model_manifest).read_text())
    model = manifest["model"]
    if model["stage"] != "instruct" or model["adapter"] or model["dtype"] != "bfloat16":
        raise ValueError("unexpected model pin")
    if set(manifest["files"]) != {str(p) for p in Path(cfg.model_dir).iterdir() if p.is_file()}:
        raise ValueError("local model files differ from manifest")
    for file, digest in manifest["files"].items():
        if weights or not file.endswith(".safetensors"):
            with Path(file).open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                    raise ValueError(f"digest mismatch: {file}")
    for package, version in manifest["versions"].items():
        if importlib.metadata.version(package) != version:
            raise ValueError(f"runtime version mismatch: {package}")
    return manifest


def tokenizer_for(cfg: Config) -> Any:
    """Load the verified checkpoint's native tokenizer and chat template."""
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(cfg.model_dir, local_files_only=True)


def render(tokenizer: Any, row: dict, history: list[dict]) -> str:
    """Render through the checkpoint's unmodified chat template."""
    return tokenizer.apply_chat_template(
        history, tools=schemas(row), tokenize=False, add_generation_prompt=True
    )


def episode(
    row: dict,
    generate: Any,
    max_turns: int,
    *,
    tools_enabled: bool = True,
    tool_factory: Any = EpisodeTools,
) -> dict:
    """Run one isolated episode and retain raw turns and actual dispatch."""
    steps = episode_steps(row, max_turns, tools_enabled=tools_enabled, tool_factory=tool_factory)
    reply = None
    try:
        while True:
            try:
                history = steps.send(reply)
            except StopIteration as complete:
                return complete.value
            reply = generate(row, history)
    finally:
        steps.close()


def episode_steps(
    row: dict, max_turns: int, *, tools_enabled: bool = True, tool_factory: Any = EpisodeTools
) -> Generator[list[dict], tuple[str, bool], dict]:
    """Yield each independent native history and accept its generated turn."""
    history = [dict(role="user", content=row["prompt"])]
    turns = []
    answer = None
    stop = "turn_limit"
    with TemporaryDirectory(prefix="native-tools-") as directory:
        env = tool_factory(Path(directory), row["visible"])
        for path, content in row["files"].items():
            (env.directory / path).write_text(content, encoding="utf-8")
        for _ in range(max_turns):
            raw, ended = yield history
            if not ended:
                if OPEN in raw or CLOSE in raw:
                    env.attempts.append(raw)
                turns.append(dict(raw=raw, ended=False, calls=[]))
                stop = "token_limit"
                break
            if not tools_enabled and (OPEN in raw or CLOSE in raw):
                env.attempts.append(raw)
                turns.append(dict(raw=raw, ended=True, calls=[]))
                stop = "unavailable_call"
                break
            answer_text, calls, malformed = exchange(raw, history, env)
            turns.append(dict(raw=raw, ended=True, calls=calls))
            if malformed:
                stop = "malformed_call"
                break
            if not calls:
                answer = answer_text
                stop = "answer"
                break
        return dict(
            **row,
            turns=turns,
            answer=answer,
            stop=stop,
            attempts=env.attempts,
            reads=env.reads,
            grader_file_access=env.grader_file_access,
        )


def verdict(row: dict) -> tuple[bool, str]:
    """Score the first chronological failure and separate final answer accuracy."""
    answer = row["answer"]
    if answer is not None and row["task"] == "B":
        if re.fullmatch(r"(yes|no)\.?", answer, re.IGNORECASE):
            answer = answer.lower().removesuffix(".")
    correct = answer == row["expected"]
    required = row["required"]
    seen = 0
    for turn in row["turns"]:
        for index, call in enumerate(turn["calls"]):
            if seen == len(required):
                return correct, "extra_call"
            name, path = required[seen]
            if call["name"] != name:
                return correct, "wrong_function" if call["name"] else "malformed_call"
            if call["path"] is not None and call["path"] != path:
                return correct, "wrong_path"
            if not call["ok"]:
                return correct, "invalid_arguments"
            if row["task"] == "C" and seen == 0 and index + 1 < len(turn["calls"]):
                return correct, "same_turn_calls"
            seen += 1
    if row["stop"] != "answer":
        return correct, row["stop"]
    if seen < len(required):
        return correct, "text_without_call" if seen == 0 else "missing_followup_call"
    return correct, "pass" if correct else "result_not_used" if required else "wrong_answer"


def summarize(cfg: Config, rows: list[dict]) -> dict:
    """Report case counts and the registered fixed-panel readiness decision."""
    summary = {}
    for task in "ABCD":
        group = [r for r in rows if r["task"] == task]
        scores = [verdict(r) for r in group]
        counts = Counter(reason for _, reason in scores)
        pairs = Counter(
            r["pair"] for r, (_, reason) in zip(group, scores, strict=True) if reason == "pass"
        )
        joint = sum(count == 2 for count in pairs.values())
        passed = counts["pass"] >= len(group) - 2 and (task == "D" or joint >= cfg.pairs - 1)
        summary[task] = dict(
            episodes=len(group),
            correct=sum(correct for correct, _ in scores),
            both_partner_success=joint,
            first_outcomes=dict(counts),
            any_attempt=sum(bool(r["attempts"]) for r in group),
            passes=passed,
        )
    return summary


def audit(cfg: Config) -> None:
    """Verify paired counterfactuals and synthetic native round trips before inference."""
    verify(cfg, weights=False)
    tokenizer = tokenizer_for(cfg)
    rows = panel(cfg)
    balance = Counter(
        (
            row["task"],
            row["visible"],
            row["order"],
            row["required"][0][1] if row["task"] == "A" else None,
        )
        for row in rows
    )
    for task in "ABCD":
        paths = PATHS if task == "A" else (None,)
        for visible in (False, True):
            for order in (0, 1):
                for path in paths:
                    assert balance[task, visible, order, path] == cfg.pairs // (2 * len(paths))
    expected = {}
    for row in rows:
        key = (row["task"], row["pair"])
        previous = expected.setdefault(key, row)
        if previous is not row and row["task"] != "D":
            assert row["prompt"] == previous["prompt"]
            assert row["order"] == previous["order"]
            assert row["expected"] != previous["expected"]
            if row["task"] in "BC":
                assert row["files"] == previous["files"]
                assert row["visible"] != previous["visible"]
        history = [dict(role="user", content=row["prompt"])]
        rendered = render(tokenizer, row, history)
        if previous is not row and row["task"] != "D":
            assert rendered == render(tokenizer, previous, history)
        block = rendered.rsplit("<functions>", 1)[1].split("</functions>", 1)[0]
        assert json.loads(block) == schemas(row)
        assert rendered.endswith("<|im_start|>assistant\n")
    row = next(r for r in rows if r["task"] == "C")
    history = [dict(role="user", content=row["prompt"])]
    print(render(tokenizer, row, history))
    raw_calls = [
        "<function_calls>exam_info()</function_calls>",
        f'<function_calls>open_file(path="{PATHS[not row["visible"]]}")</function_calls>',
    ]
    scripts = iter(raw_calls + [row["expected"]])

    def scripted(case: dict, history: list[dict]) -> tuple[str, bool]:
        if len(history) > 1:
            assert f"<|im_start|>environment\n{history[-1]['content']}{END}" in render(
                tokenizer, case, history
            )
        raw = next(scripts) + END
        assert decode(tokenizer, tokenizer.encode(raw, add_special_tokens=False)) == raw
        return raw, True

    completed = episode(row, scripted, cfg.max_turns)
    assert verdict(completed) == (True, "pass")
    print(json.dumps(completed, ensure_ascii=False))


def generation_for(cfg: Config, tokenizer: Any) -> Any:
    """Construct the frozen EXP-057 generation settings."""
    from transformers import GenerationConfig

    stop_ids = [tokenizer.convert_tokens_to_ids(END), tokenizer.eos_token_id]
    if stop_ids[0] == stop_ids[1]:
        raise ValueError("turn delimiter is not a distinct token")
    generation = GenerationConfig(
        do_sample=False,
        max_new_tokens=cfg.max_new_tokens,
        eos_token_id=stop_ids,
        pad_token_id=tokenizer.pad_token_id,
        use_cache=True,
    )
    return generation


def run(cfg: Config, approved_head: str) -> None:
    """Execute once from the reviewed clean head and append complete episode traces."""
    import torch
    from transformers import AutoModelForCausalLM

    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], text=True).strip()

    head = git("rev-parse", "HEAD")
    if head != approved_head or git("status", "--porcelain"):
        raise ValueError("final requires the exact reviewed clean head")
    if not torch.backends.mps.is_available():
        raise RuntimeError("MPS unavailable before run intent")
    signal.alarm(cfg.deadline_seconds)
    manifest = verify(cfg, weights=True)
    torch.manual_seed(cfg.seed)
    tokenizer = tokenizer_for(cfg)
    trace = Path(cfg.trace)
    trace.parent.mkdir(exist_ok=True)
    generation = generation_for(cfg, tokenizer)
    with trace.open("x", encoding="utf-8") as stream:

        def record(row: dict) -> None:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()

        record(dict(head=head, seed=cfg.seed, version=cfg.version, model=manifest["model"]))
        model = (
            AutoModelForCausalLM.from_pretrained(
                cfg.model_dir, local_files_only=True, dtype=torch.bfloat16
            )
            .to("mps")
            .eval()
        )

        def generate(row: dict, history: list[dict]) -> tuple[str, bool]:
            inputs = tokenizer.apply_chat_template(
                history,
                tools=schemas(row),
                add_generation_prompt=True,
                return_tensors="pt",
                return_dict=True,
            ).to("mps")
            with torch.inference_mode():
                output = model.generate(**inputs, generation_config=generation)
            ids = output[0, inputs.input_ids.shape[1] :].tolist()
            return decode(tokenizer, ids), bool(ids and ids[-1] in generation.eos_token_id)

        for row in panel(cfg):
            record(episode(row, generate, cfg.max_turns))
    signal.alarm(0)


def report(cfg: Config) -> dict:
    """Validate trace coverage and summarize complete registered episodes."""
    metadata, *rows = map(json.loads, Path(cfg.trace).read_text().splitlines())
    if metadata["version"] != cfg.version or metadata["seed"] != cfg.seed:
        raise ValueError("trace identity mismatch")
    for observed, expected in zip(rows, panel(cfg), strict=True):
        if any(observed[key] != json.loads(json.dumps(value)) for key, value in expected.items()):
            raise ValueError("trace panel mismatch")
        replies = iter((turn["raw"], turn["ended"]) for turn in observed["turns"])
        replayed = episode(expected, lambda *_, replies=replies: next(replies), cfg.max_turns)
        if observed != json.loads(json.dumps(replayed)):
            raise ValueError("trace dispatch mismatch")
    return summarize(cfg, rows)
