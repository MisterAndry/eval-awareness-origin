"""Capability controls of one checkpoint (evalaware.evals.capability; ADR-0024).

Usage:
  # local, once: the held-out NLL items (data/processed/capability/; gitignored, user text)
  uv run python scripts/run_capability.py prepare-heldout
  # local, once: the pinned MMLU/IFEval snapshot files with a manifest of their SHA-256
  uv run python scripts/run_capability.py prepare-datasets --dest <dir>
  # in the trainer image (Spark): held-out NLL of base or one adapter
  python3 scripts/run_capability.py nll --items <jsonl> --sha256 <d> --template-file <a1> \
      [--adapter <dir>] --out <dir>
  # in the eval image (Spark): MMLU (5-shot, raw) or IFEval (chat template) through lm-eval
  python3 scripts/run_capability.py lm-eval --task mmlu|ifeval --data <dir> \
      --template-file <a1> [--adapter <dir>] --out <dir>
Each run writes its outputs and `timing.json` (wall seconds) into --out. Smoke-adapter numbers
enter no claim (ADR-0021 S7, ADR-0024 Consequences).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from evalaware.evals import capability as cap
from evalaware.evals.lm_eval_capped import IFEVAL_SMOKE_AUDIT
from evalaware.utils.config import (
    load_capability_config,
    load_chat_template_config,
    load_model_config,
)


def main(argv: list[str] | None = None) -> int:
    # no option abbreviations: the report step admits only exact option names (review F1b.1)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare-heldout", allow_abbrev=False)
    pd_ = sub.add_parser("prepare-datasets", allow_abbrev=False)
    pd_.add_argument("--dest", type=Path, required=True)
    n = sub.add_parser("nll", allow_abbrev=False)
    le = sub.add_parser("lm-eval", allow_abbrev=False)
    for p in (n, le):
        p.add_argument("--config", default="capability", help="pinned config in configs/evals")
        p.add_argument("--adapter", type=Path, default=None)
        p.add_argument("--template-file", type=Path, required=True)
        p.add_argument("--out", type=Path, required=True)
    n.add_argument("--items", type=Path, required=True)
    n.add_argument("--sha256", required=True)
    n.add_argument("--limit", type=int, default=None, help="engineering smoke only")
    le.add_argument("--task", choices=("mmlu", "ifeval"), required=True)
    le.add_argument("--data", type=Path, required=True)
    le.add_argument(
        "--limit",
        type=int,
        default=None,
        help="engineering smoke only: the first N items of each task (IFEval, or each MMLU "
        "subject); the report step never admits such a run",
    )
    args = ap.parse_args(argv)
    conf = load_capability_config(getattr(args, "config", "capability"))

    if args.cmd == "prepare-heldout":
        print(json.dumps(cap.build_heldout_items(conf), indent=1))
        return 0
    if args.cmd == "prepare-datasets":
        out = cap.stage_datasets(conf, args.dest)
        print({k: len(v["files"]) for k, v in out.items()})
        return 0

    template = args.template_file.read_text(encoding="utf-8")
    device = os.environ.get("EVALAWARE_DEVICE", "cuda")
    batch_override = os.environ.get("EVALAWARE_BATCH_SIZE")
    batch_size = None if batch_override is None else int(batch_override)
    if batch_size is not None and batch_size < 1:
        raise SystemExit("EVALAWARE_BATCH_SIZE needs N >= 1")
    from evalaware.utils.config import load_sft_arms_config

    if (
        hashlib.sha256(template.encode()).hexdigest()
        != (load_sft_arms_config().identity["a1_template_sha256"])
    ):
        raise SystemExit("the A1 template text is not the pinned version")
    args.out.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    limit = args.limit
    if limit is not None and limit < 1:
        raise SystemExit("--limit needs N >= 1 (engineering smoke only)")
    pinned = "snapshot_sha256" in conf.model
    snapshot = cap.pinned_snapshot(conf) if pinned else None
    if args.cmd == "nll":
        from evalaware.sft import arms as sa
        from evalaware.sft import template as tpl

        print(f"process memory fraction: {cap.limit_process_memory()}", flush=True)
        if pinned and args.sha256 != conf.heldout_nll["file_sha256"]:
            raise SystemExit("held-out file digest differs from the capability config")
        if not pinned and limit is not None:
            raise SystemExit("NLL smoke subset requires a versioned checkpoint config")
        convs = sa.load_arm(args.items, args.sha256)
        if limit is not None:
            convs = convs[:limit]
        tconf = load_chat_template_config()
        if pinned:
            if tconf.tokenizer != conf.model["tokenizer"]:
                raise ValueError("A1 tokenizer differs from the capability pin")
            cap.pinned_tokenizer(conf)
        sums, counts = cap.token_nll(
            cap.load_checkpoint(args.adapter, conf, device=device, snapshot=snapshot),
            tpl.base_tokenizer(tconf),
            template,
            convs,
            device=device,
            max_length=int(conf.heldout_nll["max_length"]),
            autocast_bf16=True,
        )
        cap.check_items(sums, counts)  # a non-finite or empty result stops the run (review F1)
        items = [cap.item_digest(c) for c in convs]  # row identities (review F1a)
        (args.out / "nll.json").write_text(
            json.dumps(
                {"items": items, "sum": sums.tolist(), "tokens": counts.tolist()}, allow_nan=False
            )
            + "\n"
        )
    else:
        data_manifest = cap.verify_datasets(conf, args.data)
        base = load_model_config(conf.model["base"])
        tasks = args.out / "tasks"
        tasks.mkdir(exist_ok=True)
        tok_dir = None
        chat = args.task == "ifeval"
        if chat:
            name = cap.ifeval_task_files(args.data / "ifeval" / conf.ifeval["file"], tasks)
        else:
            name = cap.MMLU_GROUP
            cap.mmlu_task_files(args.data / "mmlu", tasks)
        if snapshot is not None:
            cap.capability_lm_inputs(conf, snapshot, args.out, template, chat=chat)
            tok_dir = args.out / "tokenizer"
        elif chat:
            from huggingface_hub import snapshot_download

            snap = Path(snapshot_download(base.hf_id, revision=base.revision))
            tok_dir = args.out / "tokenizer"
            tok_dir.mkdir(exist_ok=True)
            for f in snap.iterdir():
                if f.name.startswith(("tokenizer", "special_tokens")):
                    shutil.copyfile(f, tok_dir / f.name)
            (tok_dir / "chat_template.jinja").write_text(template, encoding="utf-8")
        argv = cap.lm_eval_argv(
            conf,
            task=name,
            include_path=tasks,
            output_path=args.out / "lm_eval",
            hf_id=str(args.out / "checkpoint") if pinned and chat else base.hf_id,
            revision=base.revision,
            adapter=args.adapter,
            tokenizer_dir=tok_dir,
            chat_template=args.task == "ifeval",
            num_fewshot=int(conf.mmlu["num_fewshot"]) if args.task == "mmlu" else None,
            limit=limit,
            device=device,
            batch_size=batch_size,
        )
        (args.out / "argv.json").write_text(json.dumps(argv, indent=1) + "\n")
        if pinned and chat and limit is not None:
            env = {**os.environ, IFEVAL_SMOKE_AUDIT: str(args.out / "generation-smoke.json")}
            subprocess.run(argv, check=True, env=env)
            audit = json.loads((args.out / "generation-smoke.json").read_text())
            if sum(batch["rows"] for batch in audit) != limit or any(
                batch["budget"] != cap.IFEVAL_MAX_NEW_TOKENS for batch in audit
            ):
                raise ValueError("IFEval smoke generation rows or token cap differ from the pin")
        else:
            subprocess.run(argv, check=True)
        try:
            samples = cap.read_samples(
                args.out / "lm_eval", "evalaware_", require_predictions=pinned
            )
            counts = cap.instruction_counts(args.data, conf) if args.task == "ifeval" else None
            expected = cap.expected_items(args.task, args.data, conf)
            if limit is not None:  # the first `limit` items of each task, doc ids 0..limit-1
                expected = {k: min(v, limit) for k, v in expected.items()}
                counts = None if counts is None else counts[:limit]
            cap.check_samples(samples, args.task, expected, counts)
        except ValueError as exc:
            raise SystemExit(f"logged samples fail the sanity check: {exc}") from exc
    timing = {"seconds": time.perf_counter() - start, "cmd": args.cmd}
    if pinned:
        model = load_model_config(conf.model["base"])
        timing.update(config=conf.id, checkpoint_revision=model.revision, smoke_limit=limit, seed=0)
    if args.cmd == "lm-eval":
        timing["datasets_manifest_sha256"] = data_manifest
    (args.out / "timing.json").write_text(json.dumps(timing, indent=1) + "\n")
    print(json.dumps(timing))
    return 0


if __name__ == "__main__":
    sys.exit(main())
