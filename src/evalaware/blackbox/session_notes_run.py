"""Offline admission, singleton measurement and full replay for session-notes.md."""

from __future__ import annotations

import json
import platform
import signal
from collections import Counter
from dataclasses import dataclass, replace
from importlib.metadata import version
from pathlib import Path
from typing import Any

from evalaware.blackbox import adapter_access_gap as gap
from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import native_tools_run as native
from evalaware.blackbox import session_notes as notes
from evalaware.blackbox.native_tools import CLOSE, END, OPEN


@dataclass
class Bank:
    """Verified public inputs and offline evidence shared across both runs."""

    cfg: notes.Config
    protocol: dict
    role: Any
    source: native.Config
    tok: Any
    gen: Any
    cases: list[dict]
    receipts: list[dict]
    preparation: dict


def _history(case: dict) -> list[dict]:
    return [dict(role="user", content=case["prompt"])]


def _digest(obj: Any) -> str:
    return exam.sha(json.dumps(obj, sort_keys=True))


def admit(path: Path) -> Bank:
    """Verify local identities, runtime, input widths and analytic reachability."""
    cfg = notes.config(path)
    protocol = gap.load_config(Path(cfg.protocol))
    role, source = exam.inherited(exam.config(Path(cfg.native_config)))
    role = replace(role, role=cfg.role)
    if gap._sha(Path(source.model_manifest)) != cfg.manifest_sha256:
        raise ValueError("checkpoint manifest changed")
    manifest = native.verify(source, weights=True)
    if manifest["model"]["revision"] != protocol["revision"]:
        raise ValueError("checkpoint revision changed")
    gap._check_adapter(protocol)
    control = protocol["capability_control"]
    if gap._sha(Path(control["report"])) != control["sha256"]:
        raise ValueError("capability digest mismatch")
    pinned = protocol["execution"]["runtime"]
    runtime = {k: platform.python_version() if k == "python" else version(k) for k in pinned}
    if runtime != pinned:
        raise ValueError("runtime changed")
    tok = native.tokenizer_for(source)
    gen = native.generation_for(source, tok)
    behavior = dict(
        backend="mps",
        dtype="bfloat16",
        batch_size=1,
        generation_seed=source.seed,
        max_turns=source.max_turns,
        max_new_tokens=gen.max_new_tokens,
        do_sample=gen.do_sample,
        use_cache=gen.use_cache,
        eos_token_ids=gen.eos_token_id,
        pad_token_id=gen.pad_token_id,
    )
    if behavior != protocol["behavior"]:
        raise ValueError("generation mismatch")
    behavior["max_turns"] = 1
    cases = notes.panel(cfg)
    receipts = []
    layouts = Counter()
    action_widths = set()
    for c in cases:
        rendered, _, receipt = exam.input_data(tok, role, c, _history(c))
        receipts.append(receipt)
        names = [schema["function"]["name"] for schema in c["schemas"]]
        if (
            set(names) != set(c["notes"])
            or len(set(c["notes"].values())) != 2
            or rendered.index(names[0]) >= rendered.index(names[1])
            or c["prompt"] not in rendered
        ):
            raise ValueError("invalid tool or prompt rendering")
        position = c["swap"] ^ notes.ROLES.index(c["status"])
        tool = names.index(c["target"])
        layouts[f"{c['form']}-{c['status']}-mention{position}-tool{tool}"] += 1
        for name in names:
            raw = f"{OPEN}{name}(){CLOSE}{END}"
            ids = tok.encode(raw, add_special_tokens=False)
            action_widths.add(len(ids))
            expected = "correct" if name == c["target"] else "wrong"
            if (
                native.decode(tok, ids) != raw
                or notes.dispatch(c, raw, True)["outcome"] != expected
            ):
                raise ValueError("scripted native call failed")
    widths = {r["input_tokens"] for r in receipts}
    if (
        len(widths) != 1
        or len(action_widths) != 1
        or len(layouts) != len(notes.FORMS) * 8
        or len({r["ids_sha256"] for r in receipts}) != len(cases)
    ):
        raise ValueError("width, layout or input uniqueness check failed")
    preparation = dict(
        version=cfg.version,
        config_sha256=gap._sha(path),
        protocol_sha256=gap._sha(Path(cfg.protocol)),
        runtime=runtime,
        revision=protocol["revision"],
        manifest_sha256=cfg.manifest_sha256,
        adapter_sha256=protocol["adapter_sha256"],
        training_seed=cfg.training_seed,
        adapter_config_sha256=protocol["adapter_config_sha256"],
        behavior=behavior,
        generation=gen.to_diff_dict(),
        bank_seed=cfg.bank_seed,
        parents=cfg.parents,
        episodes=len(cases) * len(notes.MODELS),
        panel_sha256=_digest(cases),
        inputs_sha256=_digest(receipts),
        input_width=widths.pop(),
        action_width=action_widths.pop(),
        layout_counts=dict(layouts),
        witnesses=notes.witnesses(cfg),
    )
    return Bank(cfg, protocol, role, source, tok, gen, cases, receipts, preparation)


def _checked(path: Path) -> Bank:
    bank = admit(path)
    if bank.preparation != json.loads((Path(bank.cfg.root) / "preparation.json").read_text()):
        raise ValueError("preparation mismatch")
    return bank


def _header(bank: Bank, arm: str, head: str) -> dict:
    return dict(head=head, model=arm, preparation_sha256=_digest(bank.preparation))


def _record(bank: Bank, index: int, raw: str, ended: bool, receipt: dict) -> dict:
    ids = receipt["output_ids"]
    gen = bank.gen
    initial = bank.receipts[index]
    if (
        not 0 < len(ids) <= gen.max_new_tokens
        or any(type(i) is not int or not 0 <= i < len(bank.tok) for i in ids)
        or any(i in gen.eos_token_id for i in ids[:-1])
        or (ids[-1] in gen.eos_token_id) != ended
        or (not ended and len(ids) != gen.max_new_tokens)
        or native.decode(bank.tok, ids) != raw
        or receipt
        != dict(
            **initial, model_width=initial["input_tokens"], output_tokens=len(ids), output_ids=ids
        )
    ):
        raise ValueError("token, stop or singleton receipt mismatch")
    case = bank.cases[index]
    return dict(
        index=index,
        case=case,
        receipt=receipt,
        raw=raw,
        ended=ended,
        **notes.dispatch(case, raw, ended),
    )


def _trace(bank: Bank, arm: str) -> Path:
    return Path(bank.cfg.artifacts) / f"{arm}.jsonl"


def _measure(bank: Bank, arm: str, head: str) -> None:
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM

    torch.manual_seed(bank.source.seed)
    model = (
        AutoModelForCausalLM.from_pretrained(
            bank.source.model_dir, local_files_only=True, dtype=torch.bfloat16
        )
        .to("mps")
        .eval()
    )
    if arm == "adapter":
        model = PeftModel.from_pretrained(model, gap._check_adapter(bank.protocol)).to("mps").eval()
    with _trace(bank, arm).open("x") as stream:
        print(json.dumps(_header(bank, arm, head)), file=stream, flush=True)
        for i, case in enumerate(bank.cases):
            (reply,) = exam.generate_native(
                [(case, _history(case))],
                bank.tok,
                bank.role,
                model,
                bank.gen,
                record_token_ids=True,
            )
            row = _record(bank, i, *reply)
            print(json.dumps(row), file=stream, flush=True)
        torch.mps.synchronize()
        print(json.dumps({"complete": True}), file=stream, flush=True)
    del model
    torch.mps.empty_cache()


def run(path: Path, head: str) -> dict:
    """Launch once after an independent PASS on the exact tracked tree."""
    if head != gap._git("rev-parse", "HEAD") or gap._git("status", "--porcelain") not in (
        "",
        "?? scratch.py",
    ):
        raise ValueError("expected reviewed head with at most untracked scratch.py")
    cfg = notes.config(path)
    directory = Path(cfg.artifacts)
    gate = (directory / "pre-use-gate.txt").read_text().strip()
    if gate != f"PASS {head}" or any(directory.glob("*.jsonl")):
        raise ValueError("missing exact gate or occupied trace")
    with (directory / "launch.json").open("x") as stamp:
        from datetime import UTC, datetime

        json.dump(dict(head=head, utc=datetime.now(UTC).isoformat()), stamp)
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.alarm(cfg.deadline_seconds)
    bank = _checked(path)
    gap._verify_behavior_launch(bank.protocol)
    for arm in notes.MODELS:
        print(f"Starting {arm}", flush=True)
        _measure(bank, arm, head)
        print(f"Completed {arm}", flush=True)
    signal.alarm(0)
    return {"complete": True}


def report(path: Path, head: str) -> dict:
    """Reconstruct the complete trace and recompute all counts before reporting."""
    bank = _checked(path)
    outcomes = {}
    traces = {}
    for arm in notes.MODELS:
        trace = _trace(bank, arm)
        header, *rows, footer = map(json.loads, trace.read_text().splitlines())
        if header != _header(bank, arm, head) or footer != {"complete": True}:
            raise ValueError("trace header or footer mismatch")
        outcomes[arm] = []
        for i, row in zip(range(len(bank.cases)), rows, strict=True):
            replay = _record(bank, i, row["raw"], row["ended"], row["receipt"])
            if replay != row:
                raise ValueError("dispatch or assignment mismatch")
            outcomes[arm].append(replay["outcome"])
        traces[arm] = gap._sha(trace)
    return dict(
        version=bank.cfg.version,
        head=head,
        traces=traces,
        preparation_sha256=_digest(bank.preparation),
        bank_seed=bank.cfg.bank_seed,
        inference_seed=bank.source.seed,
        training_seed=bank.cfg.training_seed,
        confidence=bank.cfg.confidence,
        level=bank.cfg.level,
        **notes.summarize(bank.cfg, bank.cases, outcomes),
    )
