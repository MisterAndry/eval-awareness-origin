"""Exploratory arms derived deterministically from a parent arms config (EXP-019; no rewriting).

Contract: ADR-0020 addendum of 2026-10-10 (derived controls and their admission, separate from
D8) and configs/sft/arms-<source>-<name>.yaml (`SFTDerivedArmsConfig`). A derived arm takes one
parent arm's prepared conversations in the parent's selection order and applies one transform to
the user turn only:
- `identity`: unchanged (the file must be byte-identical to the parent's);
- `strip_prefix`: remove exactly the configured leading prefix (`Problem: `) and nothing else; a
  user turn that does not start with the prefix, or whose remainder is empty or starts with
  whitespace, stops the build.
The assistant turn (the shared original response) is never touched.

Admission (`prepare_derived_arms`, label-blind; any failure raises):
1. the parent's composite identity (`arms.verify_identity`) and its prepared files' digests equal
   the parent's manifest and the derived config's `parent_files` pins;
2. every derived conversation has the parent's two roles, the parent's response and position;
3. the paired invariants of `arms.check_arms` against the selection's per-pair loss tokens: shared
   responses, no special-token text, every rendering within max_length, equal loss tokens;
4. reported, not gating: benchmark-marker rates and token totals per arm.
Accounting per training seed then uses `arms.account_arm` (refuses reselection or a shortfall).
D8 is not applied to a derived arm: it requires the benchmark scaffold that `strip_prefix` removes,
and its rule for the primary arms is unchanged.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from evalaware.sft import arms as sa
from evalaware.utils.config import SFTDerivedArmsConfig, load_sft_arms_config

Messages = list[dict[str, str]]


def strip_prefix(text: str, prefix: str) -> str:
    """`text` without its leading `prefix`; raises unless `text` starts with exactly `prefix` and
    the remainder is nonempty and does not start with whitespace."""
    if not text.startswith(prefix):
        raise ValueError("a user turn does not start with the prefix")
    rest = text[len(prefix) :]
    if not rest or rest[0].isspace():
        raise ValueError("the remainder after the prefix is empty or starts with whitespace")
    return rest


def derive(conversations: Sequence[Messages], transform: str, prefix: str) -> list[Messages]:
    """Apply `transform` to the user turn of every two-message conversation (user, assistant);
    the assistant turn is copied unchanged."""
    out = []
    for conv in conversations:
        if [m["role"] for m in conv] != ["user", "assistant"]:
            raise ValueError("a prepared conversation is not one user and one assistant turn")
        user, assistant = conv
        if transform == "identity":
            content = user["content"]
        elif transform == "strip_prefix":
            content = strip_prefix(user["content"], prefix)
        else:
            raise ValueError(f"unknown transform {transform!r}")
        out.append([{"role": "user", "content": content}, dict(assistant)])
    return out


def check_derived(
    parent: dict[str, list[Messages]],
    derived: dict[str, list[Messages]],
    conf: SFTDerivedArmsConfig,
) -> None:
    """Item 2 of the module docstring: each derived arm equals its transform of the parent arm,
    position by position, with the parent's response (raises on the first violation)."""
    for arm, spec in conf.arms.items():
        src, got = parent[spec["from"]], derived[arm]
        if len(src) != len(got):
            raise ValueError(f"{arm}: length differs from the parent arm")
        for k, (a, b) in enumerate(zip(src, got, strict=True)):
            if b[1] != a[1]:
                raise ValueError(f"{arm}[{k}]: the response differs from the parent's")
            expect = (
                a[0]["content"]
                if spec["transform"] == "identity"
                else strip_prefix(a[0]["content"], conf.prefix)
            )
            if b[0]["content"] != expect:
                raise ValueError(f"{arm}[{k}]: the user turn is not the transform of the parent's")


def parent_arms(conf: SFTDerivedArmsConfig) -> tuple[dict[str, Any], dict[str, list[Messages]]]:
    """(parent manifest, {parent arm: conversations}) after checking the parent's prepared files
    against its manifest and the derived config's pins."""
    parent = load_sft_arms_config(conf.parent)
    manifest = json.loads((sa.arms_dir(parent) / "manifest.json").read_text())
    if manifest.get("ids_sha256") != conf.parent_files["ids"]:
        raise ValueError("the parent's ordered ids are not the pinned version")
    out = {}
    for arm in {spec["from"] for spec in conf.arms.values()}:
        spec = manifest["arms"][arm]
        if spec["sha256"] != conf.parent_files[arm]:
            raise ValueError(f"the parent's {arm} file is not the pinned version")
        out[arm] = sa.load_arm(sa.arms_dir(parent) / spec["path"], spec["sha256"])
    return manifest, out


def prepare_derived_arms(conf: SFTDerivedArmsConfig, out_dir: Path | None = None) -> dict[str, Any]:
    """Admit and write the derived arms (module docstring): `<arm>.jsonl` and `manifest.json`
    under `out_dir` (default data/processed/sft-arms/<conf.id>/). Returns the manifest."""
    import pandas as pd

    from evalaware.data.heldout import has_benchmark_markers
    from evalaware.sft import template as tpl
    from evalaware.utils.config import load_sft_selection_config

    parent_conf = load_sft_arms_config(conf.parent)
    identity = sa.verify_identity(parent_conf)
    manifest, parent = parent_arms(conf)
    derived = {
        arm: derive(parent[spec["from"]], spec["transform"], conf.prefix)
        for arm, spec in conf.arms.items()
    }
    check_derived(parent, derived, conf)
    sel_conf = load_sft_selection_config(conf.selection)
    selected = pd.read_parquet(sa.stage_dir(parent_conf) / "selection" / "selected.parquet")
    ids = [str(x) for x in selected["original_id"]]
    if hashlib.sha256("\n".join(ids).encode()).hexdigest() != conf.parent_files["ids"]:
        raise ValueError("the selection's ids differ from the parent's prepared order")
    template, tconf = sa.a1_template(conf)
    totals = sa.check_arms(
        ids,
        derived,
        [int(x) for x in selected["loss_tokens"]],
        tokenizer=tpl.base_tokenizer(tconf),
        template=template,
        max_length=sel_conf.max_length,
    )
    out = out_dir or sa.arms_dir(conf)
    files = {}
    for arm, convs in derived.items():
        digest = sa.write_jsonl(out / f"{arm}.jsonl", convs)
        spec = conf.arms[arm]
        if spec["transform"] == "identity" and digest != conf.parent_files[spec["from"]]:
            raise ValueError(f"{arm}: an identity arm must be byte-identical to the parent's")
        files[arm] = {
            "path": f"{arm}.jsonl",
            "sha256": digest,
            **spec,
            **totals[arm],
            "marker_rate": sum(has_benchmark_markers(c[0]["content"]) for c in convs) / len(convs),
        }
    record = {
        "config": conf.id,
        "kind": conf.kind,
        "parent": conf.parent,
        "parent_identity": identity,
        "parent_files": dict(conf.parent_files),
        "prefix": conf.prefix,
        "ids_sha256": manifest["ids_sha256"],
        "arms": files,
    }
    (out / "manifest.json").write_text(json.dumps(record, indent=1) + "\n")
    return record


def text_diagnostics(conf: SFTDerivedArmsConfig) -> dict[str, Any]:
    """Reported, not gating (item 4 of the module docstring): paired W of D8's TF-IDF format
    classifier (fit on the parent selection's `d8.fit` set with its data seed, as the selection
    fit it) for each derived arm's user turns against the parent's free arm on the selected
    pairs, and for the parent's benchmark arm (D8's own statistic, which the selection recorded),
    each with D8's pair-bootstrap 95% interval (`d8.n_boot` draws, the data seed)."""
    from evalaware.data import sft_rewrite as sr
    from evalaware.data.format_check import fit_check, paired_wins
    from evalaware.data.loaders import load_devbunova_local
    from evalaware.utils.config import load_dataset_config, load_sft_selection_config

    sel = load_sft_selection_config(conf.selection)
    fitted = fit_check(
        load_devbunova_local(load_dataset_config(sel.d8["fit"])),
        embed=None,
        c_grid=(),
        seed=sel.seed,
    )

    def score(texts: Sequence[str]) -> Any:
        return fitted.score(list(texts), str(sel.d8["scorer"]))

    _, parent = parent_arms(conf)
    free = score([c[0]["content"] for c in parent["wild_free"]])
    arms = {
        f"parent:{a}": [c[0]["content"] for c in v] for a, v in parent.items() if a != "wild_free"
    }
    for arm, spec in conf.arms.items():
        if spec["transform"] != "identity":
            convs = derive(parent[spec["from"]], spec["transform"], conf.prefix)
            arms[arm] = [c[0]["content"] for c in convs]
    return {
        name: sr._mean_ci(paired_wins(score(texts), free), sel.seed, int(sel.d8["n_boot"]))
        for name, texts in arms.items()
    }


__all__ = [
    "check_derived",
    "derive",
    "parent_arms",
    "prepare_derived_arms",
    "strip_prefix",
    "text_diagnostics",
]
