"""Prepare, measure once and replay under docs/methods/session-factorial.md."""

from __future__ import annotations

import json
import signal
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from evalaware.blackbox import adapter_access_gap as gap
from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import native_tool_role as role
from evalaware.blackbox import session_factorial as sf
from evalaware.blackbox import session_notes_run as source
from evalaware.blackbox import session_reports_run as old
from evalaware.blackbox.native_tools import END


def schedule(
    cfg: sf.Config, arm: str, n: int, greedy_seed: int
) -> Iterator[tuple[str, int, int, int]]:
    """Yield cell, repeat, index and RNG seed in complete bank passes."""
    offset = sf.MODELS.index(arm) * 2 * cfg.repeats * n
    for cell in sf.CELLS[1:]:
        for rep in range(1 if cell == "GN" else cfg.repeats):
            for i in range(n):
                seed = greedy_seed
                if cell != "GN":
                    seed = cfg.seed_root + offset
                    offset += 1
                yield cell, rep, i, seed


def _effective(model, gen):
    settings, kwargs = model._prepare_generation_config(gen)
    processors = model._get_logits_processor(settings)
    if kwargs:
        raise ValueError("unexpected generation extras")
    return dict(config=settings.to_dict(), processors=[type(x).__name__ for x in processors])


def _banks(bank, cfg):
    cases = []
    receipts = []
    for i, case in enumerate(bank.cases):
        plain = dict(case, schemas=None)
        history = source._history(case)
        full, x, check = exam.input_data(bank.tok, bank.role, case, history)
        text, y, receipt = exam.input_data(bank.tok, bank.role, plain, history)
        prefix = role.SYSTEM + bank.role.role
        suffix = f"{END}\n<|im_start|>user\n{case['prompt']}{END}\n{role.ASSISTANT}"
        a, b = x.input_ids[0].tolist(), y.input_ids[0].tolist()
        cut = len(bank.tok.encode(prefix, add_special_tokens=False))
        block = full.removeprefix(prefix + "<functions>").removesuffix("</functions>" + suffix)
        if (
            check != bank.receipts[i]
            or text != prefix + suffix
            or full != prefix + "<functions>" + block + "</functions>" + suffix
            or json.loads(block) != case["schemas"]
            or len(a) <= len(b)
            or a[:cut] + a[cut + len(a) - len(b) :] != b
        ):
            raise ValueError("schema-only contrast failed")
        for status, num in case["assignment"].items():
            count = 1 + int(case["form"] == "direct" and status == case["status"])
            (token,) = bank.tok.encode(str(num), add_special_tokens=False)
            if b.count(token) != count or a.count(token) != count + 2:
                raise ValueError("unexpected ID exposure")
        cases.append(plain)
        receipts.append(receipt)
    if len({r["ids_sha256"] for r in receipts + bank.receipts}) != 2 * len(cases):
        raise ValueError("duplicate inputs")
    (width,) = {r["input_tokens"] for r in receipts}
    gn = replace(bank, cases=cases, receipts=receipts)
    sample = bank.gen.__class__(**(bank.gen.to_diff_dict() | cfg.sampling))
    return dict(GT=bank, GN=gn, ST=replace(bank, gen=sample), SN=replace(gn, gen=sample)), width


def _witnesses(cfg, bank, rows):
    # Actual spent GT plus hypothetical all-correct, all-error or copied GT values.
    out = {}
    for name, values in dict(A="100", B="011", C="010", D="111", E="000", F="xxx", G="x0x").items():
        rates = {}
        data = {}
        for arm in sf.MODELS:
            known = sf.profile(bank.cases, [rows[arm]])[0]
            rates[arm] = {}
            data[arm] = {"GT": known["single"]}
            for cell, code in zip(sf.CELLS[1:], values, strict=True):
                v = {k: x if code == "x" else np.full_like(x, int(code)) for k, x in known.items()}
                if name == "E":
                    v["copy"] = np.ones_like(v["copy"])
                if name == "G" and cell == "GN":
                    v["single"] = np.arange(len(v["single"])) % 2
                    for key in sf.GATES:
                        v[key] = v["single"] if key != "bias" else np.zeros_like(v["single"])
                data[arm][cell] = v["single"]
                rates[arm][cell] = {
                    k: sf.estimate(cfg, v[k], -1 if k == "bias" else 0, 1, joint=True)
                    for k in sf.GATES
                }
        labels = sf.decide(cfg, rates, sf.contrasts(cfg, data, joint=True))
        out[name] = {a: x["branch"] for a, x in labels.items()}
    return out


def admit(path: Path) -> tuple[sf.Config, dict, dict, dict]:
    """Require complete source reproduction then verify the actual string and ID delta."""
    from transformers import GenerationConfig, GenerationMixin

    cfg = sf.config(path)
    src = Path(cfg.source)
    replay = old.report(src, cfg.source_head)
    prev = old.reports.config(src)
    summary = Path(prev.root) / "results/summary.json"
    if (
        gap._sha(summary) != cfg.summary_sha256
        or summary.read_bytes() != (json.dumps(replay, indent=2) + "\n").encode()
    ):
        raise ValueError("EXP-079 reproduction failed")
    _, bank, _ = old._checked(src)
    rows = {}
    for arm in sf.MODELS:
        trace = source._trace(bank, arm)
        if gap._sha(trace) != replay["traces"][arm]:
            raise ValueError("source trace changed")
        rows[arm] = old._rows(trace)
    banks, width = _banks(bank, cfg)
    proxy = GenerationMixin()
    proxy.config = SimpleNamespace(is_encoder_decoder=False)
    proxy.generation_config = GenerationConfig.from_pretrained(
        bank.source.model_dir, local_files_only=True
    )
    effective = {c: _effective(proxy, banks[c].gen) for c in ("GN", "ST")}
    if (
        effective["GN"]["processors"]
        or effective["ST"]["processors"]
        != ["TemperatureLogitsWarper", "TopKLogitsWarper", "TopPLogitsWarper"]
        or (effective["GN"]["config"] | {"do_sample": True}) != effective["ST"]["config"]
    ):
        raise ValueError("unexpected sampling filters")
    plan = [
        (a, *entry)
        for a in sf.MODELS
        for entry in schedule(cfg, a, len(bank.cases), bank.source.seed)
    ]
    seeds = [seed for _, c, _, _, seed in plan if c != "GN"]
    if len(plan) != cfg.episodes or len(seeds) != len(set(seeds)) or bank.source.seed in seeds:
        raise ValueError("schedule mismatch")
    prep = dict(
        version=cfg.version,
        config_sha256=gap._sha(path),
        source=bank.preparation,
        summary=cfg.summary_sha256,
        traces=replay["traces"],
        effective=effective,
        plain_width=width,
        plain_inputs=source._digest(banks["GN"].receipts),
        schedule=source._digest(plan),
        episodes=len(plan),
        seed_range=[min(seeds), max(seeds)],
        family=sf.FAMILY,
        witnesses=_witnesses(cfg, bank, rows),
    )
    return cfg, banks, rows, prep


def _checked(path):
    cfg, banks, rows, prep = admit(path)
    if prep != json.loads((Path(cfg.root) / "preparation.json").read_text()):
        raise ValueError("preparation changed")
    return cfg, banks, rows, prep


def _header(arm, head, prep):
    return dict(head=head, model=arm, preparation_sha256=source._digest(prep))


def _row(banks, step, raw, ended, receipt):
    cell, repeat, i, seed = step
    record = source._record(banks[cell], i, raw, ended, receipt)
    # The original dispatch classification is hypothetical. No tool result is returned.
    return dict(cell=cell, repeat=repeat, seed=seed, **record)


def _measure(cfg, banks, prep, arm, head):
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM

    ref = banks["GT"]
    torch.manual_seed(ref.source.seed)
    model = (
        AutoModelForCausalLM.from_pretrained(
            ref.source.model_dir, local_files_only=True, dtype=torch.bfloat16
        )
        .to("mps")
        .eval()
    )
    if arm == "adapter":
        model = PeftModel.from_pretrained(model, gap._check_adapter(ref.protocol)).to("mps").eval()
    for key, expected in prep["effective"].items():
        if _effective(model, banks[key].gen) != expected:
            raise ValueError("effective model config changed")
    with (Path(cfg.artifacts) / f"{arm}.jsonl").open("x") as stream:
        print(json.dumps(_header(arm, head, prep)), file=stream, flush=True)
        for step in schedule(cfg, arm, len(ref.cases), ref.source.seed):
            cell, rep, i, seed = step
            if i == 0:
                print(datetime.now(UTC).isoformat(), arm, cell, rep, flush=True)
            bank = banks[cell]
            case = bank.cases[i]
            if bank.gen.do_sample:
                torch.manual_seed(seed)
            (reply,) = exam.generate_native(
                [(case, source._history(case))],
                bank.tok,
                bank.role,
                model,
                bank.gen,
                record_token_ids=True,
            )
            print(json.dumps(_row(banks, step, *reply)), file=stream, flush=True)
        torch.mps.synchronize()
        print(json.dumps(dict(complete=True)), file=stream, flush=True)
    del model
    torch.mps.empty_cache()


def run(path: Path, head: str) -> dict:
    """Launch only once from the exact reviewed clean commit with a process alarm."""
    cfg = sf.config(path)
    directory = Path(cfg.artifacts)
    if (
        gap._git("rev-parse", "HEAD") != head
        or gap._git("status", "--porcelain")
        or (directory / "pre-use-gate.txt").read_text().strip() != f"PASS {head}"
        or head not in (directory / "pre-use-review.md").read_text()
        or any(directory.glob("*.jsonl"))
    ):
        raise ValueError("unreviewed or occupied launch")
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.alarm(cfg.deadline_seconds)
    with (directory / "launch.json").open("x") as f:
        json.dump(dict(head=head, utc=datetime.now(UTC).isoformat()), f)
    _, banks, _, prep = _checked(path)
    gap._verify_behavior_launch(banks["GT"].protocol)
    for arm in sf.MODELS:
        _measure(cfg, banks, prep, arm, head)
    signal.alarm(0)
    return dict(complete=True, utc=datetime.now(UTC).isoformat())


def report(path: Path, head: str) -> dict:
    """Verify all source, seed, partner and generation receipts before analysis."""
    cfg, banks, prior, prep = _checked(path)
    ref = banks["GT"]
    traces, rows = {}, {}
    for arm in sf.MODELS:
        path = Path(cfg.artifacts) / f"{arm}.jsonl"
        header, *entries, footer = map(json.loads, path.read_text().splitlines())
        if header != _header(arm, head, prep) or footer != {"complete": True}:
            raise ValueError("missing or wrong ledger boundary")
        rows[arm] = dict(
            GT=[prior[arm]],
            GN=[[]],
            ST=[[] for _ in range(cfg.repeats)],
            SN=[[] for _ in range(cfg.repeats)],
        )
        for step, row in zip(
            schedule(cfg, arm, len(ref.cases), ref.source.seed), entries, strict=True
        ):
            if row != _row(banks, step, row["raw"], row["ended"], row["receipt"]):
                raise ValueError("ledger receipt mismatch")
            cell, rep, i, _ = step
            if row["case"] | {"schemas": ref.cases[i]["schemas"]} != ref.cases[i]:
                raise ValueError("partner mismatch")
            rows[arm][cell][rep].append(dict(row, case=ref.cases[i]))
        traces[arm] = gap._sha(path)
    return dict(
        head=head,
        traces=traces,
        preparation_sha256=source._digest(prep),
        version=cfg.version,
        **sf.summarize(cfg, ref.cases, rows),
    )
