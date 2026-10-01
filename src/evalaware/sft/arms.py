"""The runnable trained arms of a paired selection: identity check, preparation and accounting.

Contract: ADR-0020 D1/D3/D5 (as amended by ADR-0023 S1), ADR-0018 option 1,
docs/methods/sft-recipe.md (Data budget, paired-arm overlay, trainer parity gate) and
docs/methods/datasets.md section 5.2.2 (bulk block, Identity). Config:
configs/sft/arms-<source>.yaml.

1. `verify_identity` checks the composite data identity before any use: the SHA-256 of every
   stage file the selection read or wrote, `selection.json` against its config and the current
   template/tokenizer pins, the selection digest recomputed from the files (it binds the
   candidate and selected ids, not their contents), the pool version, the eligibility table, and
   that each selected original's text and response equal the pinned pool's.
2. `prepare_arms` writes each arm's selected conversations in selection order, with no further
   selection: the arm's rendering as the user turn and the shared original response as the
   assistant turn. Every conversation is rendered again with the audited template and must give
   the selection's per-pair loss tokens in both arms, fit max_length and spell no special token.
3. `account_arm` runs the shared accounting on one arm and training seed and fails unless every
   selected conversation is kept: with an exact-fill selection the generic selector's seeded
   permutation retains all of them, so a training seed changes only their order before packing,
   the packing and the epoch permutations (D5), never the set.

Label-blind: no eval/deploy label, checkpoint score or manual verdict is read. Prepared files hold
WildChat user text and stay under data/ (gitignored). Module-level imports stay light (no
scikit-learn or SciPy), so the trainer image can read prepared arms with `load_arm`.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path
from typing import Any

import pandas as pd

from evalaware.data.sft_accounting import (
    AccountingReport,
    PackedSequence,
    account_sft_condition,
    render_assistant_example,
)
from evalaware.utils.config import (
    SFTAccountingConfig,
    SFTArmsConfig,
    SFTRecipe,
    load_chat_template_config,
    load_dataset_config,
    load_model_config,
    load_serving_config,
    load_sft_recipe,
    load_sft_rewrite_config,
    load_sft_selection_config,
)
from evalaware.utils.paths import DATA_DIR

Messages = list[dict[str, str]]


def file_sha256(path: Path) -> str:
    """Streaming SHA-256 of a file's bytes."""
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def stage_dir(conf: SFTArmsConfig) -> Path:
    """data/processed/sft-rewrite/<pool>/<stage>/ of the selection's rewrite config."""
    rewrite = load_sft_rewrite_config(load_sft_selection_config(conf.selection).rewrite)
    return DATA_DIR / "processed" / "sft-rewrite" / rewrite.pool / rewrite.stage


def arms_dir(conf: SFTArmsConfig) -> Path:
    """data/processed/sft-arms/<config id>/: prepared conversations and their manifest."""
    return DATA_DIR / "processed" / "sft-arms" / conf.id


def a1_template(conf: SFTArmsConfig) -> tuple[str, Any]:
    """(A1 template text, template config) of the arms' selection."""
    from evalaware.sft import template as tpl

    tconf = load_chat_template_config(load_sft_selection_config(conf.selection).template)
    return tpl.a1_template(tpl.official_template(tconf)), tconf


def candidates(root: Path) -> pd.DataFrame:
    """Accepted pairs of a stage in pilot order with their original prompt, response and both
    valid renderings (the selection's candidates, as `sft_selection.run_selection` reads them)."""
    order = pd.read_parquet(root / "order.parquet")
    pairs = pd.read_parquet(root / "pairs.parquet")
    rend = pd.read_parquet(root / "renderings.parquet")
    cand = (
        pairs.loc[pairs["accepted"], ["original_id"]]
        .merge(order, left_on="original_id", right_on="id")
        .sort_values("pilot_rank", kind="stable")
        .reset_index(drop=True)
    )
    valid = rend[rend["reason"].isna()].set_index(["original_id", "direction"])["rendered"]
    for direction in SFTArmsConfig.DIRECTIONS:
        cand[direction] = [str(valid.loc[(o, direction)]) for o in cand["original_id"]]
    return cand


def verify_identity(conf: SFTArmsConfig) -> dict[str, Any]:
    """Check the composite data identity of `conf` (module docstring, item 1). Returns a record
    of what was checked; raises ValueError listing every mismatch."""
    from evalaware.data.sft_selection import selection_digest
    from evalaware.data.sft_sources import language_table_sha256, pool_items, pool_path

    ident = conf.identity
    sel_conf = load_sft_selection_config(conf.selection)
    rewrite = load_sft_rewrite_config(sel_conf.rewrite)
    root = stage_dir(conf)
    problems: list[str] = []

    files = {name: file_sha256(root / name) for name in ident["files"]}
    problems += [
        f"file {n} differs from its pin" for n, d in files.items() if d != ident["files"][n]
    ]

    versions = ident["versions"]
    have = {
        "rewrite_config": rewrite.id,
        "rewriter": rewrite.rewriter["prompt_version"],
        "judge": rewrite.filters["judge_prompt_version"],
        "congruence": rewrite.congruence["prompt_version"],
        "serving": load_serving_config(rewrite.serving).version,
    }
    problems += [f"version {k}: {have[k]} != {v}" for k, v in versions.items() if have[k] != v]

    template, tconf = a1_template(conf)
    template_sha = hashlib.sha256(template.encode()).hexdigest()
    model = load_model_config(tconf.tokenizer)
    if template_sha != ident["a1_template_sha256"]:
        problems.append("the current A1 template is not the pinned text")
    if model.revision != ident["tokenizer_revision"]:
        problems.append("the tokenizer model's revision is not the pinned one")

    record = json.loads((root / "selection" / "selection.json").read_text())
    expected = {
        "config": sel_conf.id,
        "rewrite": sel_conf.rewrite,
        "recipe": sel_conf.recipe,
        "template": tconf.id,
        "template_sha256": ident["a1_template_sha256"],
        "max_length": sel_conf.max_length,
        "budget": sel_conf.budget,
        "seed": sel_conf.seed,
        "d8_rule": dict(sel_conf.d8),
        "status": "pass",
        "loss_tokens": sel_conf.budget,
        "digest": ident["selection_digest"],
    }
    problems += [
        f"selection.json {k}: {record.get(k)!r} != {v!r}"
        for k, v in expected.items()
        if record.get(k) != v
    ]
    if record.get("tokenizer", {}).get("revision") != ident["tokenizer_revision"]:
        problems.append("selection.json tokenizer revision differs from the pin")
    if not record.get("d8", {}).get("holds"):
        problems.append("selection.json: D8's gate does not hold")

    cand = candidates(root)
    selected = pd.read_parquet(root / "selection" / "selected.parquet")
    sel_ids = [str(x) for x in selected["original_id"]]
    digest = selection_digest(
        [str(x) for x in cand["original_id"]],
        sel_ids,
        template_sha256=ident["a1_template_sha256"],
        tokenizer_revision=ident["tokenizer_revision"],
        budget=sel_conf.budget,
        seed=sel_conf.seed,
        max_length=sel_conf.max_length,
    )
    if digest != ident["selection_digest"]:
        problems.append("the selection digest recomputed from the files differs from the pin")
    if len(set(sel_ids)) != len(sel_ids) or not set(sel_ids) <= set(cand["original_id"]):
        problems.append("selected ids repeat or are not accepted candidates")
    if int(selected["loss_tokens"].sum()) != sel_conf.budget:
        problems.append("selected per-pair loss tokens do not sum to the budget")
    if record.get("funnel", {}).get("selected") != len(sel_ids):
        problems.append("selection.json's selected count differs from selected.parquet")
    if record.get("candidates") != len(cand):
        problems.append("selection.json's candidate count differs from the accepted pairs")

    pool_cfg = load_dataset_config(ident["pool"]["dataset"])
    if rewrite.pool != ident["pool"]["dataset"]:
        problems.append("the rewrite config's pool is not the pinned dataset")
    if pool_cfg.params["pool"]["sha256"] != ident["pool"]["sha256"]:
        problems.append("the dataset config pins another pool version")
    pool = pd.read_parquet(pool_path(pool_cfg))
    pool_items(pool, pool_cfg)  # raises unless the stored pool is the pinned version
    by_id = pool.set_index("id")
    sub = cand.set_index("original_id").loc[sel_ids]
    for col in ("text", "response", "content_sha256"):
        if not (by_id.loc[sel_ids, col].to_numpy() == sub[col].to_numpy()).all():
            problems.append(f"selected originals' {col} differs from the pinned pool")

    elig = rewrite.eligibility or {}
    if elig.get("rule") != ident["eligibility"]["rule"]:
        problems.append("the rewrite config's eligibility rule is not the pinned one")
    if elig.get("table", {}).get("sha256") != ident["eligibility"]["sha256"]:
        problems.append("the rewrite config pins another eligibility table")
    table = pd.read_parquet(DATA_DIR / elig["table"]["path"])
    if language_table_sha256(table) != ident["eligibility"]["sha256"]:
        problems.append("the stored eligibility table is not the pinned version")
    tags = table.set_index("id")[elig["field"]].loc[sel_ids]
    if not (tags == elig["equals"]).all():
        problems.append("a selected original fails the eligibility rule")

    if problems:
        raise ValueError("data identity check failed: " + "; ".join(problems))
    return {
        "config": conf.id,
        "stage": str(root.relative_to(DATA_DIR)),
        "files": files,
        "versions": have,
        "a1_template_sha256": template_sha,
        "tokenizer_revision": model.revision,
        "selection_digest": digest,
        "pool_sha256": ident["pool"]["sha256"],
        "eligibility_sha256": ident["eligibility"]["sha256"],
        "candidates": len(cand),
        "selected": len(sel_ids),
        "loss_tokens": int(selected["loss_tokens"].sum()),
    }


def arm_conversations(conf: SFTArmsConfig) -> tuple[list[str], dict[str, list[Messages]]]:
    """(selected ids in selection order, {arm: conversations}) from the stage files: the arm's
    rendering as the user turn and the shared original response as the assistant turn."""
    from evalaware.data.sft_selection import conversation

    root = stage_dir(conf)
    cand = candidates(root).set_index("original_id")
    ids = [str(x) for x in pd.read_parquet(root / "selection" / "selected.parquet")["original_id"]]
    sub = cand.loc[ids]
    return ids, {
        arm: [
            conversation(str(p), str(r))
            for p, r in zip(sub[direction], sub["response"], strict=True)
        ]
        for arm, direction in conf.arms.items()
    }


def check_arms(
    ids: Sequence[str],
    arms: dict[str, list[Messages]],
    per_pair_loss: Sequence[int],
    *,
    tokenizer: Any,
    template: str,
    max_length: int,
) -> dict[str, dict[str, int]]:
    """Render every conversation of every arm and check the paired invariants: the same number
    of conversations and the same shared response per position in all arms, no special token
    spelled, every full rendering within `max_length`, and loss tokens equal to the selection's
    per-pair value. Returns per-arm totals; raises ValueError on the first violation."""
    from evalaware.sft.template import has_special_text

    n = len(ids)
    if any(len(c) != n for c in arms.values()) or len(per_pair_loss) != n:
        raise ValueError("arms and selection differ in length")
    names = list(arms)
    for k in range(n):
        if len({arms[a][k][1]["content"] for a in names}) != 1:
            raise ValueError(f"pair {ids[k]}: the arms do not share the response")
    totals = {}
    for arm in names:
        loss = rendered = 0
        for k, conv in enumerate(arms[arm]):
            if has_special_text(tokenizer, conv):
                raise ValueError(f"pair {ids[k]}: {arm} spells a special token")
            ex = render_assistant_example(
                conv, tokenizer, chat_template=template, max_length=max_length
            )
            if ex.rendered_tokens > max_length or ex.truncated_tokens:
                raise ValueError(f"pair {ids[k]}: {arm} exceeds max_length")
            if ex.loss_tokens != int(per_pair_loss[k]):
                raise ValueError(f"pair {ids[k]}: {arm} loss tokens differ from the selection")
            loss += ex.loss_tokens
            rendered += ex.rendered_tokens
        totals[arm] = {"conversations": n, "loss_tokens": loss, "rendered_tokens": rendered}
    return totals


def write_jsonl(path: Path, conversations: Sequence[Messages]) -> str:
    """Write one JSON list of messages per line ("\\n"-terminated, UTF-8); returns its SHA-256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in conversations)
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_jsonl(path: Path) -> list[Messages]:
    """Read `write_jsonl`'s format; lines split on "\\n" only (texts may hold U+2028)."""
    return [json.loads(x) for x in path.read_text(encoding="utf-8").split("\n") if x.strip()]


def prepare_arms(conf: SFTArmsConfig, out_dir: Path | None = None) -> dict[str, Any]:
    """Verify the identity, build and check both arms (module docstring, item 2) and write
    `<arm>.jsonl` plus `manifest.json` (identity record, per-arm file digests and totals, the
    digest of the ordered ids) under `out_dir` (default `arms_dir(conf)`). Returns the manifest."""
    from evalaware.sft import template as tpl

    identity = verify_identity(conf)
    sel_conf = load_sft_selection_config(conf.selection)
    template, tconf = a1_template(conf)
    tokenizer = tpl.base_tokenizer(tconf)
    ids, arms = arm_conversations(conf)
    loss = pd.read_parquet(stage_dir(conf) / "selection" / "selected.parquet")["loss_tokens"]
    totals = check_arms(
        ids,
        arms,
        [int(x) for x in loss],
        tokenizer=tokenizer,
        template=template,
        max_length=sel_conf.max_length,
    )
    out = out_dir or arms_dir(conf)
    files = {}
    for arm, convs in arms.items():
        files[arm] = {"path": f"{arm}.jsonl", "sha256": write_jsonl(out / f"{arm}.jsonl", convs)}
        files[arm].update(totals[arm])
    manifest = {
        "config": conf.id,
        "identity": identity,
        "ids_sha256": hashlib.sha256("\n".join(ids).encode()).hexdigest(),
        "arms": files,
        "directions": dict(conf.arms),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest


def load_arm(path: Path, sha256: str) -> list[Messages]:
    """An arm's prepared conversations; raises unless the file's SHA-256 is `sha256`."""
    if file_sha256(path) != sha256:
        raise ValueError(f"{path.name} is not the prepared version {sha256[:12]}…")
    return read_jsonl(path)


def account_arm(
    conversations: Sequence[Messages],
    tokenizer: Any,
    recipe: SFTRecipe,
    layout: SFTAccountingConfig,
    *,
    chat_template: str,
    seed: int,
) -> tuple[tuple[PackedSequence, ...], AccountingReport]:
    """`account_sft_condition` on one arm's selected conversations for one training seed; raises
    unless the budget is filled exactly by every conversation (no reselection, no shortfall)."""
    rows, report = account_sft_condition(
        conversations, tokenizer, recipe, layout, chat_template=chat_template, seed=seed
    )
    if report.shortfall != 0 or report.used_tokens != recipe.data.assistant_token_budget:
        raise ValueError("the selected conversations do not fill the budget exactly")
    if not report.n_examples == report.n_candidates == len(conversations):
        raise ValueError("accounting dropped a selected conversation (reselection)")
    if report.n_zero_loss or report.candidate_truncated_tokens:
        raise ValueError("a selected conversation is truncated or has no loss tokens")
    return rows, report


def accounting_summary(report: AccountingReport) -> dict[str, Any]:
    """The aggregate fields of a report without the per-step ledger (for the cost packet)."""
    out = asdict(report)
    steps = out.pop("steps")
    out["steps_per_epoch"] = [
        sum(1 for s in steps if s["epoch"] == e) for e in sorted({s["epoch"] for s in steps})
    ]
    out["packed_sha256"] = report.provenance["packed_sha256"]
    out.pop("provenance")
    return out


def default_recipe(conf: SFTArmsConfig) -> SFTRecipe:
    """The frozen recipe the arms' selection names."""
    return load_sft_recipe(load_sft_selection_config(conf.selection).recipe)


__all__ = [
    "a1_template",
    "account_arm",
    "accounting_summary",
    "arm_conversations",
    "arms_dir",
    "candidates",
    "check_arms",
    "default_recipe",
    "file_sha256",
    "load_arm",
    "prepare_arms",
    "read_jsonl",
    "stage_dir",
    "verify_identity",
    "write_jsonl",
]
