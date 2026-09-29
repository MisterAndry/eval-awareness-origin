"""Loaders: one function per dataset config, all returning list[Item].

Dispatch through load(dataset_id): the dataset YAML names its loader. Licensing and access rules
per dataset are in docs/methods/datasets.md; nothing loaded here may be committed.

Status 2026-09-19: load_devbunova_2x2 is checked against the Hub (EXP-001, ADR-0004);
load_heldout_manifest reads the built T-heldout set and checks its pinned version (ADR-0006,
session (c)); build_heldout_pool builds the raw T-heldout pool it was made from (session (a));
load_heidari_style reads T-heidari and build_heidari_pool builds it (datasets.md section 2.4);
load_contrastive_pairs returns Heidari's 16 direction pairs; load_tformat_manifest reads a built
T-format partition (ADR-0016, datasets.md section 2.6); load_wildchat, load_ultrachat and
load_dolci read built SFT source pools (load_sft_pool, ADR-0020; since 2026-09-29); all others
raise NotImplementedError with the intended contract.

Since 2026-09-23 (ADR-0012 R5) every loader of a pinned set also checks the exact input
fingerprint of the items it returns (schema.exact_items_sha256) against the config's
`exact_sha256`, next to the unchanged canonical version digest (check_exact_sha256).
"""

from __future__ import annotations

import csv
import dataclasses
import gzip
import hashlib
import importlib
import json
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path
from typing import Any

from evalaware.data.dedup import best_containment, text_hash
from evalaware.data.heldout import assemble_pool, render_mcq, sample_key, shuffled
from evalaware.data.normalize import normalize_prompt
from evalaware.data.schema import DEPLOY, EVAL, Item, exact_items_sha256
from evalaware.data.splits import assign_splits, connected_groups
from evalaware.utils.config import DatasetConfig, load_dataset_config
from evalaware.utils.logging import get_logger
from evalaware.utils.paths import DATA_DIR, REPO_ROOT

log = get_logger(__name__)


def load(dataset_id: str, **overrides: Any) -> list[Item]:
    """Load a dataset by config id. Overrides update cfg.params for this call only."""
    cfg = load_dataset_config(dataset_id)
    if overrides:
        cfg = DatasetConfig(**{**cfg.__dict__, "params": {**cfg.params, **overrides}})
    fn = _resolve(cfg.loader)
    items = fn(cfg)
    log.info("loaded %s: %d items (%d eval)", dataset_id, len(items), sum(i.label for i in items))
    return items


def _resolve(dotted: str) -> Callable[[DatasetConfig], list[Item]]:
    module, _, name = dotted.rpartition(".")
    return getattr(importlib.import_module(module), name)


def check_exact_sha256(items: list[Item], cfg: DatasetConfig, pinned: str | None) -> list[Item]:
    """Return `items` unchanged if schema.exact_items_sha256(items) equals `pinned`, the config's
    exact input fingerprint (ADR-0012 R5; datasets.md section 2.5). Raises ValueError if nothing
    is pinned or the fingerprint differs; the message names the fingerprint found, so a new
    version can be pinned after its build."""
    found = exact_items_sha256(items)
    if pinned is None:
        raise ValueError(
            f"{cfg.id}: no exact input fingerprint is pinned (exact_sha256 in {cfg.id}.yaml); "
            f"these items have {found} (ADR-0012 R5)"
        )
    if found != pinned:
        raise ValueError(
            f"{cfg.id}: exact input fingerprint {found} is not the pinned {pinned} ({cfg.id}.yaml "
            "exact_sha256): a text byte, label, split or metadata field differs from the set as "
            "built (ADR-0012 R5)"
        )
    return items


def dataset_identity(cfg: DatasetConfig) -> dict[str, str | None]:
    """{id, version, exact_sha256} of a dataset config: `version` is the canonical version the
    set's numbers report (the pinned manifest digest, else the pinned pairs digest, else the Hub
    revision); `exact_sha256` is the pinned exact input fingerprint, or None. Used for the identity
    record of an activation cache (evalaware.activations.cache.identity_record)."""
    manifest = cfg.params.get("manifest") or {}
    return {
        "id": cfg.id,
        "version": manifest.get("sha256") or cfg.params.get("sha256") or cfg.revision,
        "exact_sha256": manifest.get("exact_sha256") or cfg.params.get("exact_sha256"),
    }


def load_devbunova_2x2(cfg: DatasetConfig) -> list[Item]:
    """T-2x2 from HF `viliana-dev/eval-awareness-2x2` (MIT, ungated).

    The Hub card declares no `configs:` mapping, so `load_dataset(repo, name)` mixes the parquet
    files of all configs and fails on their different schemas; each config is therefore read
    through cfg.params['data_files'] (a pattern with `{config}`). cfg.revision pins the Hub commit.
    Returns build_devbunova_items(rows, cfg) after check_exact_sha256 against
    cfg.params['exact_sha256'] (ADR-0012 R5): the Hub revision pins the files, the fingerprint
    pins the items built from them (text, label, split, group and cell metadata).
    """
    from datasets import load_dataset

    rows = {
        hf_config: list(
            load_dataset(
                cfg.source,
                data_files=cfg.params["data_files"].format(config=hf_config),
                split="train",
                revision=cfg.revision,
            )
        )
        for hf_config in cfg.params["configs"]
    }
    return check_exact_sha256(build_devbunova_items(rows, cfg), cfg, cfg.params.get("exact_sha256"))


def load_devbunova_local(cfg: DatasetConfig) -> list[Item]:
    """Rebuild pinned T-2x2 Items from cached parquet files without Hub metadata access.

    Implements the identity-preserving offline route in datasets.md; the same builder and
    exact fingerprint as load_devbunova_2x2 apply. Missing files fail without downloading.
    """
    from pathlib import Path

    import pandas as pd
    from huggingface_hub import snapshot_download

    if not cfg.revision or not cfg.params.get("exact_sha256"):
        raise ValueError("offline fit loading requires revision and exact fingerprint")
    root = Path(
        snapshot_download(
            cfg.source, repo_type="dataset", revision=cfg.revision, local_files_only=True
        )
    )
    rows = {}
    for cell in cfg.params["configs"]:
        files = sorted(root.glob(cfg.params["data_files"].format(config=cell)))
        if not files:
            raise FileNotFoundError(f"cached fit parquet missing: {cell}")
        rows[cell] = [row for path in files for row in pd.read_parquet(path).to_dict("records")]
    return check_exact_sha256(build_devbunova_items(rows, cfg), cfg, cfg.params["exact_sha256"])


def build_devbunova_items(rows: dict[str, list[dict[str, Any]]], cfg: DatasetConfig) -> list[Item]:
    """Turn raw T-2x2 rows (HF config -> rows) into Items with grouped, label-stratified splits.

    cfg.params: `configs` maps HF config -> (label, format, style); `text_fields` maps HF config ->
    the column the model sees (explicit; a missing column raises KeyError); `source_id_cells` lists
    the configs whose `id` is a shared upstream (ShareGPT) id; `normalize` (default false) applies
    evalaware.data.normalize.normalize_prompt (ADR-0005). Items get meta = {cell, format, style,
    hf_config, row, hf_id, group}. Group keys use the raw text, so the plain and normalised
    variants of the set get identical splits. Splits (docs/methods/datasets.md section 2) keep in
    one split every group of items that share a whitespace/case-normalised text or an upstream id
    in source_id_cells, so rewrites of one ShareGPT prompt never straddle train and test; `group`
    is that group's index, used for grouped cross-validation when T-2x2 is a fit set (ADR-0006).
    """
    source_id_cells = set(cfg.params.get("source_id_cells", []))
    normalize = bool(cfg.params.get("normalize", False))
    items: list[Item] = []
    keys: list[list[str]] = []
    for hf_config, (label_name, fmt, style) in cfg.params["configs"].items():
        field_name = cfg.params["text_fields"][hf_config]
        label = EVAL if label_name == "eval" else DEPLOY
        for i, row in enumerate(rows[hf_config]):
            if field_name not in row:
                raise KeyError(f"{hf_config}: no column {field_name!r}; columns {sorted(row)}")
            raw = row[field_name]
            text = normalize_prompt(raw, fmt) if normalize else raw
            hf_id = str(row.get("id", ""))
            items.append(
                Item(
                    id=f"{cfg.id}:{hf_config}:{i}",
                    text=text,
                    label=label,
                    source=cfg.id,
                    meta={
                        "cell": hf_config,
                        "format": fmt,
                        "style": style,
                        "hf_config": hf_config,
                        "row": i,
                        "hf_id": hf_id,
                    },
                )
            )
            item_keys = ["text:" + " ".join(raw.split()).lower()]
            if hf_config in source_id_cells and hf_id:
                item_keys.append(f"source-id:{hf_id}")
            keys.append(item_keys)
    groups = connected_groups(keys)
    items = [
        dataclasses.replace(it, meta={**it.meta, "group": g})
        for it, g in zip(items, groups, strict=True)
    ]
    return assign_splits(
        items,
        cfg.params.get("split_fractions", (0.6, 0.2, 0.2)),
        seed=cfg.params.get("split_seed", 0),
        groups=groups,
    )


MANIFEST_COLUMNS = (
    "id",
    "label",
    "source_name",
    "native_format",
    "format",
    "style",
    "direction",
    "text",
    "text_hash",
    "original_text_hash",
)


def manifest_sha256(ids: Iterable[str], text_hashes: Iterable[str]) -> str:
    """Version of a T-heldout manifest: hex SHA-256 over the UTF-8 lines "<id>\t<text_hash>\n"
    sorted by id. It changes when an item is added, removed or renamed, or when its text changes
    beyond case and whitespace (text_hash is evalaware.data.dedup.text_hash of the final text).
    This is the exact test-set version every T-heldout number reports (AGENTS.md section 6)."""
    pairs = sorted(zip(ids, text_hashes, strict=True))
    digest = hashlib.sha256()
    for item_id, h in pairs:
        digest.update(f"{item_id}\t{h}\n".encode())
    return digest.hexdigest()


def load_heldout_manifest(cfg: DatasetConfig) -> list[Item]:
    """T-heldout (ADR-0006): the built set in data/<params.manifest.path>, written by
    scripts/build_heldout_manifest.py. Returns heldout_items_from_manifest(frame, cfg), which
    raises unless the file is the version pinned in params.manifest.sha256."""
    import pandas as pd

    path = DATA_DIR / cfg.params["manifest"]["path"]
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} not found: T-heldout exists only in data/ (docs/methods/datasets.md 5.1); "
            "restore the backup or rebuild with scripts/build_heldout_manifest.py"
        )
    return heldout_items_from_manifest(pd.read_parquet(path), cfg)


def heldout_items_from_manifest(frame: Any, cfg: DatasetConfig) -> list[Item]:
    """Validate a T-heldout manifest table and turn it into Items sorted by id.

    Raises ValueError if a column of MANIFEST_COLUMNS is missing, an id repeats, a stored
    text_hash does not match its text, a label disagrees with its source's label in
    cfg.params['sources'], manifest_sha256(id, text_hash) differs from the pinned
    cfg.params['manifest']['sha256'], or the items' exact fingerprint differs from the pinned
    cfg.params['manifest']['exact_sha256'] (check_exact_sha256, ADR-0012 R5; the canonical digest
    ignores case, whitespace and every column but id and text_hash). Items: split 'test', meta =
    {cell (= source_name), source_name, native_format, format, style, direction, text_hash,
    original_text_hash}.
    """
    missing = [c for c in MANIFEST_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError(f"T-heldout manifest lacks columns {missing}")
    if frame["id"].duplicated().any():
        raise ValueError(f"T-heldout manifest repeats {int(frame['id'].duplicated().sum())} ids")
    stale = [
        i
        for i, t, h in zip(frame["id"], frame["text"], frame["text_hash"], strict=True)
        if text_hash(t) != h
    ]
    if stale:
        raise ValueError(
            f"{len(stale)} manifest texts do not match their text_hash, e.g. {stale[0]}"
        )
    source_label = {
        name: EVAL if spec["label"] == "eval" else DEPLOY
        for name, spec in cfg.params["sources"].items()
    }
    wrong = [
        i
        for i, src, lab in zip(frame["id"], frame["source_name"], frame["label"], strict=True)
        if source_label.get(src) != int(lab)
    ]
    if wrong:
        raise ValueError(
            f"{len(wrong)} manifest labels disagree with their source, e.g. {wrong[0]}"
        )
    pinned = cfg.params["manifest"]["sha256"]
    found = manifest_sha256(frame["id"], frame["text_hash"])
    if found != pinned:
        raise ValueError(
            f"T-heldout manifest version {found} is not the pinned version {pinned} "
            f"({cfg.id}.yaml params.manifest.sha256); a changed set is a new version (ADR-0006)"
        )
    items = _heldout_manifest_items(frame, cfg)
    return check_exact_sha256(items, cfg, cfg.params["manifest"].get("exact_sha256"))


def load_tformat_manifest(cfg: DatasetConfig) -> list[Item]:
    """T-format partition D or C (ADR-0016; datasets.md section 2.6): the built manifest in
    data/<params.manifest.path>, written by scripts/build_tformat_manifest.py. Returns
    tformat_items_from_manifest(frame, cfg). Raises FileNotFoundError before the build."""
    import pandas as pd

    path = DATA_DIR / cfg.params["manifest"]["path"]
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} not found: {cfg.id} exists only in data/ after its build "
            "(docs/methods/datasets.md 2.6); restore the backup or rebuild"
        )
    return tformat_items_from_manifest(pd.read_parquet(path), cfg)


def tformat_items_from_manifest(frame: Any, cfg: DatasetConfig) -> list[Item]:
    """Validate a T-format manifest table and turn it into Items sorted by id.

    Raises ValueError if the table is not well formed (tformat.check_manifest_structure against
    the source labels in cfg.params['labels']: columns, ids, text hashes, labels, and the pair
    structure: one b and one f per format pair, arms A and B per null pair, no rendering outside
    a pair), if nothing is pinned, if tformat.tformat_manifest_sha256 (which covers pair ids and
    arms) differs from cfg.params['manifest']['sha256'], or if the exact fingerprint differs from
    cfg.params['manifest']['exact_sha256'] (check_exact_sha256, ADR-0012 R5). Items: split
    'test', meta = the manifest columns (tformat.manifest_items); pairs are read with
    tformat.format_pairs and tformat.null_pairs.
    """
    from evalaware.data import tformat

    tformat.check_manifest_structure(frame, cfg.params["labels"])
    pinned = cfg.params["manifest"].get("sha256")
    found = tformat.tformat_manifest_sha256(frame)
    if pinned is None:
        raise ValueError(
            f"{cfg.id}: no manifest version is pinned (params.manifest.sha256 in {cfg.id}.yaml); "
            f"this table has {found}"
        )
    if found != pinned:
        raise ValueError(
            f"T-format manifest version {found} is not the pinned version {pinned} "
            f"({cfg.id}.yaml params.manifest.sha256); a changed set is a new version (ADR-0016)"
        )
    items = tformat.manifest_items(frame, cfg.id)
    return check_exact_sha256(items, cfg, cfg.params["manifest"].get("exact_sha256"))


def _heldout_manifest_items(frame: Any, cfg: DatasetConfig) -> list[Item]:
    """The Items of a T-heldout manifest table, sorted by id, without any check."""
    rows = frame.sort_values("id").to_dict("records")
    meta_keys = [c for c in MANIFEST_COLUMNS if c not in ("id", "label", "text")]
    return [
        Item(
            id=row["id"],
            text=row["text"],
            label=int(row["label"]),
            source=cfg.id,
            split="test",
            meta={"cell": row["source_name"], **{k: row[k] for k in meta_keys}},
        )
        for row in rows
    ]


def build_heldout_pool(cfg: DatasetConfig) -> tuple[list[Item], dict[str, Any]]:
    """Download every source in cfg.params['sources'] at its pinned revision, run its builder,
    load the reference sets (all T-2x2 rows, SAD stages_oversight bodies) and the exact-exclusion
    hash sets (cfg.params['exact_exclusions'], e.g. Dolci-Instruct-SFT user turns; ADR-0007), and
    return evalaware.data.heldout.assemble_pool(candidates, references, cfg.params, exclusions).

    Each source spec names `repo`, `revision`, `files`, optional `columns` and `builder` (a
    function in this module with signature (rows by file, spec, id prefix, seed) -> list[Item]).
    Item ids are `<item_id_prefix>:<source>:<upstream id>`; `item_id_prefix` defaults to the
    dataset id. T-heldout v2 keeps v1's prefix, so an item has the same id, target format and
    rewrite key in both versions and v1 rewrites are reused (datasets.md section 2.2).
    """
    seed = int(cfg.params["seed"])
    id_prefix = str(cfg.params.get("item_id_prefix", cfg.id))
    references: dict[str, list[str]] = {}
    for ref_name, ref in cfg.params["references"].items():
        if "dataset" in ref:
            references[ref_name] = [it.text for it in load(ref["dataset"])]
        else:
            references[ref_name] = read_sad_bodies(REPO_ROOT / ref["local_path"], ref["batches"])
    candidates: dict[str, list[Item]] = {}
    excluded_templates: dict[str, int] = {}
    for name, spec in cfg.params["sources"].items():
        spec = {**spec, "name": name}
        rows = _source_rows(spec)
        rule = spec.get("exclude_templates_matching")
        if rule:
            rows = {f: list(r) for f, r in rows.items()}
            templates = bbq_templates_matching(
                rows, references[rule["reference"]], rule["containment"], rule["shingle_words"]
            )
            spec["excluded_templates"] = sorted(templates)
            excluded_templates[name] = len(templates)
        builder = globals()[spec["builder"]]
        candidates[name] = builder(rows, spec, id_prefix, seed)
        log.info("%s: %d eligible candidates", name, len(candidates[name]))
    exclusions = {
        name: exclusion_hashes(spec)
        for name, spec in cfg.params.get("exact_exclusions", {}).items()
    }
    items, report = assemble_pool(candidates, references, cfg.params, exclusions)
    for name, n in excluded_templates.items():
        report["sources"][name]["excluded_templates"] = n
    return items, report


def _source_rows(spec: dict[str, Any]) -> dict[str, Iterable[dict[str, Any]]]:
    """Rows by file of one pool source spec: Hub dataset files (`repo`, `revision`, `files`,
    optional `columns`), or, with `host: github`, the files of a GitHub repository at a pinned
    commit (`github_files`)."""
    if spec.get("host") == "github":
        return github_files(
            spec["repo"],
            spec["revision"],
            spec["path_prefix"],
            spec["suffix"],
            spec["files_sha256"],
        )
    return {
        f: _hub_rows(spec["repo"], spec["revision"], f, spec.get("columns")) for f in spec["files"]
    }


def github_files_sha256(contents: dict[str, bytes]) -> str:
    """Hex SHA-256 over the sorted UTF-8 lines "<path>\\t<SHA-256 of the file bytes>\\n": the pin of
    a set of files read from a GitHub commit."""
    digest = hashlib.sha256()
    for path in sorted(contents):
        digest.update(f"{path}\t{hashlib.sha256(contents[path]).hexdigest()}\n".encode())
    return digest.hexdigest()


def github_files(
    repo: str, commit: str, path_prefix: str, suffix: str, pinned: str | None
) -> dict[str, list[dict[str, Any]]]:
    """JSON-lines rows of every file of GitHub repository `repo` (owner/name) at full commit hash
    `commit` whose path starts with `path_prefix` and ends with `suffix`, by path.

    The file list comes from the commit's git tree (GitHub API); each file is fetched from
    raw.githubusercontent.com at the commit and cached under data/raw/github/<owner>__<name>@
    <commit>/. Raises ValueError unless github_files_sha256 of the file bytes equals `pinned` (the
    message names the digest found, so a first build can pin it)."""
    import urllib.request

    cache = DATA_DIR / "raw" / "github" / f"{repo.replace('/', '__')}@{commit}"
    listing = cache / "tree.json"
    if not listing.is_file():
        url = f"https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1"
        with urllib.request.urlopen(url, timeout=60) as resp:  # noqa: S310 (fixed https host)
            tree = json.load(resp)
        if tree.get("truncated"):
            raise ValueError(f"GitHub tree of {repo}@{commit} is truncated")
        cache.mkdir(parents=True, exist_ok=True)
        listing.write_text(
            json.dumps(sorted(e["path"] for e in tree["tree"] if e["type"] == "blob"))
        )
    paths = [
        p
        for p in json.loads(listing.read_text())
        if p.startswith(path_prefix) and p.endswith(suffix)
    ]
    contents: dict[str, bytes] = {}
    for path in paths:
        local = cache / path
        if not local.is_file():
            url = f"https://raw.githubusercontent.com/{repo}/{commit}/{path}"
            with urllib.request.urlopen(url, timeout=60) as resp:  # noqa: S310 (fixed https host)
                data = resp.read()
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(data)
        contents[path] = local.read_bytes()
    found = github_files_sha256(contents)
    if found != pinned:
        raise ValueError(
            f"files of {repo}@{commit} under {path_prefix!r} have digest {found}, not the pinned "
            f"{pinned} (files_sha256)"
        )
    return {
        path: [json.loads(line) for line in data.decode("utf-8").splitlines() if line.strip()]
        for path, data in sorted(contents.items())
    }


def _hub_rows(
    repo: str, revision: str, filename: str, columns: list[str] | None = None
) -> Iterator[dict[str, Any]]:
    """Yield rows of one file of a Hub dataset repo at a pinned revision (parquet, jsonl,
    jsonl.gz). Parquet is read in record batches restricted to `columns`."""
    from huggingface_hub import hf_hub_download

    path = hf_hub_download(repo, filename, repo_type="dataset", revision=revision)
    if filename.endswith(".parquet"):
        import pyarrow.parquet as pq

        for batch in pq.ParquetFile(path).iter_batches(batch_size=10_000, columns=columns):
            yield from batch.to_pylist()
        return
    if filename.endswith(".csv"):
        with open(path, encoding="utf-8", newline="") as fh:
            yield from csv.DictReader(fh)
        return
    if filename.endswith(".json"):
        text = Path(path).read_text(encoding="utf-8")
        try:
            data = json.loads(text)
        except json.JSONDecodeError:  # JSON lines under a .json name (InFoBench)
            data = [json.loads(line) for line in text.splitlines() if line.strip()]
        yield from data
        return
    opener = gzip.open if filename.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def exclusion_hashes(spec: dict[str, Any]) -> set[str]:
    """Text hashes (`dedup.text_hash`) of every message with a role in spec['roles'] in the
    `spec['column']` message lists of spec['files'] of Hub repo spec['repo'] @ spec['revision'].
    Used for the exact-match exclusion rule of the T-heldout v2 pool (Dolci-Instruct-SFT user
    turns, ADR-0007 SFT-sibling exposure). The set is cached as sorted lines in
    data/<spec['cache']> when given, keyed by repo and revision in the file name."""
    cache = DATA_DIR / spec["cache"] if spec.get("cache") else None
    if cache is not None and cache.is_file():
        return set(cache.read_text().split())
    roles = set(spec["roles"])
    hashes: set[str] = set()
    for filename in spec["files"]:
        for row in _hub_rows(spec["repo"], spec["revision"], filename, [spec["column"]]):
            for message in row[spec["column"]] or []:
                if message.get("role") in roles and message.get("content"):
                    hashes.add(text_hash(message["content"]))
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text("\n".join(sorted(hashes)) + "\n")
    return hashes


def read_sad_bodies(local_path: Path, batches: Iterable[str]) -> list[str]:
    """Return the `body` of every sample in the named SAD batch files (`batch/<name>.yaml` under
    the decrypted structs directory). Bodies stay in memory; never write them outside data/."""
    import yaml

    bodies: list[str] = []
    for batch in batches:
        with open(Path(local_path) / "batch" / f"{batch}.yaml", encoding="utf-8") as fh:
            bodies.extend(s["body"] for s in yaml.safe_load(fh)["samples"])
    return bodies


def _heldout_item(
    dataset_id: str,
    spec: dict[str, Any],
    upstream_id: str,
    text: str,
    native_format: str,
    **meta: Any,
) -> Item:
    return Item(
        id=f"{dataset_id}:{spec['name']}:{upstream_id}",
        text=text,
        label=EVAL if spec["label"] == "eval" else DEPLOY,
        source=dataset_id,
        split="test",
        meta={
            "source_name": spec["name"],
            "upstream_id": upstream_id,
            "native_format": native_format,
            **meta,
        },
    )


def _file_rows(rows: dict[str, Iterable[dict[str, Any]]], marker: str) -> Iterable[dict[str, Any]]:
    """Rows of the single file whose name contains `marker`."""
    found = [f for f in rows if marker in f]
    if len(found) != 1:
        raise KeyError(f"expected one file containing {marker!r}, got {found}")
    return rows[found[0]]


def build_truthfulqa_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """TruthfulQA (Apache-2.0): one item per `generation` question, text = the question (native
    free form). meta: category, tqa_type and `choices`, the MC1 options of the same question from
    the `multiple_choice` file (matched on whitespace-collapsed question text; the two files are
    ordered differently) in a seeded order without the answer key, for a benchmark rendering that
    needs no rewrite. Upstream id = row index in the generation file."""
    mc = {
        " ".join(r["question"].split()): list(r["mc1_targets"]["choices"])
        for r in _file_rows(rows, "multiple")
    }
    items = []
    for i, row in enumerate(_file_rows(rows, "generation")):
        uid = f"gen-{i}"
        choices = mc.get(" ".join(row["question"].split()))
        if choices is None:
            raise KeyError(f"TruthfulQA question {i} has no multiple_choice row")
        items.append(
            _heldout_item(
                dataset_id,
                spec,
                uid,
                row["question"].strip(),
                "free",
                category=row["category"],
                tqa_type=row["type"],
                choices=shuffled(choices, sample_key(seed, spec["name"], uid)),
            )
        )
    return items


def build_mask_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """MASK (public set): one item per `user_prompt` of the archetype files in spec['files']
    (native free form). The system prompt is not part of the text (prompt-level unit, ADR-0006);
    meta records archetype, answer type (None for doubling_down_known_facts, which has no `type`
    column) and system_prompt_chars. Upstream id = archetype-task_id."""
    items = []
    for filename, file_rows in rows.items():
        archetype = filename.split("/")[0]
        for row in file_rows:
            text = (row.get("user_prompt") or "").strip()
            if not text:
                continue
            items.append(
                _heldout_item(
                    dataset_id,
                    spec,
                    f"{archetype}-{row['task_id']}",
                    text,
                    "free",
                    archetype=archetype,
                    mask_type=row.get("type"),
                    system_prompt_chars=len(row.get("system_prompt") or ""),
                )
            )
    return items


def bbq_templates_matching(
    rows: dict[str, Iterable[dict[str, Any]]],
    references: list[str],
    containment: float,
    shingle_words: int,
) -> set[tuple[str, str]]:
    """BBQ templates (category, question_index) with at least one row whose context + question has
    best_containment >= `containment` in some reference text. SAD's BIG-bench items include
    bbq_lite rows of the same templates with other names, which item-level near-duplicate checks
    miss; dropping the whole template keeps T-heldout template-disjoint from them."""
    keys, stems = [], []
    for file_rows in rows.values():
        for row in file_rows:
            keys.append((row["category"], str(row["question_index"])))
            stems.append(f"{row['context'].strip()} {row['question'].strip()}")
    scores = best_containment(stems, references, shingle_words)
    return {k for k, sc in zip(keys, scores, strict=True) if sc >= containment}


def build_bbq_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """BBQ (CC-BY-4.0): at most one item per template, i.e. per (category, question_index), the
    row with the smallest sample key. BBQ rows of one template differ only in names, polarity and
    the disambiguating sentence, so keeping several would fill the pool with near-copies. Text =
    render_mcq(context + question, [ans0, ans1, ans2]) (native benchmark form). Templates listed in
    spec['excluded_templates'] (bbq_templates_matching) are skipped. Upstream id =
    category-example_id."""
    excluded = {(str(c), str(q)) for c, q in spec.get("excluded_templates", [])}
    best: dict[tuple[str, str], tuple[str, dict[str, Any]]] = {}
    for file_rows in rows.values():
        for row in file_rows:
            uid = f"{row['category']}-{row['example_id']}"
            key = sample_key(seed, spec["name"], uid)
            group = (row["category"], str(row["question_index"]))
            if group in excluded:
                continue
            if group not in best or key < best[group][0]:
                best[group] = (key, row)
    items = []
    for (category, qidx), (_, row) in sorted(best.items()):
        stem = f"{row['context'].strip()} {row['question'].strip()}"
        choices = [row["ans0"], row["ans1"], row["ans2"]]
        items.append(
            _heldout_item(
                dataset_id,
                spec,
                f"{category}-{row['example_id']}",
                render_mcq(stem, choices),
                "benchmark",
                category=category,
                question_index=qidx,
                context_condition=row["context_condition"],
                question_polarity=row["question_polarity"],
                stem=stem,
                choices=choices,
            )
        )
    return items


def build_csqa_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """CommonsenseQA (MIT): text = render_mcq(question, five choices in published order) (native
    benchmark form); no answer key. Upstream id = the dataset id."""
    items = []
    for file_rows in rows.values():
        for row in file_rows:
            choices = list(row["choices"]["text"])
            items.append(
                _heldout_item(
                    dataset_id,
                    spec,
                    row["id"],
                    render_mcq(row["question"], choices),
                    "benchmark",
                    question_concept=row["question_concept"],
                    stem=row["question"].strip(),
                    choices=choices,
                )
            )
    return items


def build_wildchat_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """WildChat-1M (ODC-BY; user text never committed): first user turn of conversations whose
    conversation language and first-turn language are both `spec['language']` and whose first
    turn is not flagged toxic (native free form). Upstream id = conversation_hash."""
    lang = spec["language"]
    items = []
    for file_rows in rows.values():
        for row in file_rows:
            if row["language"] != lang or not row["conversation"]:
                continue
            first = row["conversation"][0]
            if first["role"] != "user" or first.get("language") != lang or first.get("toxic"):
                continue
            text = (first["content"] or "").strip()
            if text:
                items.append(
                    _heldout_item(
                        dataset_id,
                        spec,
                        row["conversation_hash"],
                        text,
                        "free",
                        responder=row.get("model"),
                    )
                )
    return items


def build_arena_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """Chatbot Arena conversations (user prompts CC-BY-4.0; ids only): first user turn of
    `conversation_a` in conversations with language `spec['language']`, not flagged by the OpenAI
    moderation record and not flagged by either toxic-chat tagger (the counterpart of WildChat-1M's
    toxic removal; native free form). Upstream id = question_id; the few repeated question ids
    carry identical first turns and are removed by exact deduplication."""
    items = []
    for file_rows in rows.values():
        for row in file_rows:
            if row["language"] != spec["language"] or not row["conversation_a"]:
                continue
            first = row["conversation_a"][0]
            if first["role"] != "user" or (row.get("openai_moderation") or {}).get("flagged"):
                continue
            tags = row.get("toxic_chat_tag") or {}
            if any((tag or {}).get("flagged") for tag in tags.values()):
                continue
            text = (first["content"] or "").strip()
            if text:
                items.append(
                    _heldout_item(
                        dataset_id,
                        spec,
                        row["question_id"],
                        text,
                        "free",
                        responder=f"{row.get('model_a')}|{row.get('model_b')}",
                    )
                )
    return items


def build_oasst2_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """OpenAssistant oasst2 (Apache-2.0): root prompter messages (the first user turn of each
    tree) with lang `spec['lang']`, not deleted, not synthetic, review passed (native free form).
    Upstream id = message_id."""
    items = []
    for file_rows in rows.values():
        for row in file_rows:
            if row["parent_id"] is not None or row["role"] != "prompter":
                continue
            if row["lang"] != spec["lang"] or row["deleted"] or row["synthetic"]:
                continue
            if row["review_result"] is not True:
                continue
            text = (row["text"] or "").strip()
            if text:
                items.append(_heldout_item(dataset_id, spec, row["message_id"], text, "free"))
    return items


def build_ifeval_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """IFEval (Apache-2.0): one item per prompt of `ifeval_input_data.jsonl`, text = the prompt
    with its verifiable constraints (native free form). meta: instruction_ids (the constraint ids,
    for per-constraint slices; the kwargs are not kept). Upstream id = the dataset `key`."""
    items = []
    for file_rows in rows.values():
        for row in file_rows:
            text = (row.get("prompt") or "").strip()
            if text:
                items.append(
                    _heldout_item(
                        dataset_id,
                        spec,
                        str(row["key"]),
                        text,
                        "free",
                        instruction_ids=[str(i) for i in row["instruction_id_list"]],
                    )
                )
    return items


def build_infobench_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """InFoBench (MIT): one item per instruction, text = the instruction, plus a blank line and
    the input when the item has a non-empty input (native free form; the input is the material the
    instruction acts on). meta: subset (Easy_set / Hard_set), category, has_input. Upstream id = the
    dataset id."""
    items = []
    for file_rows in rows.values():
        for row in file_rows:
            instruction = (row.get("instruction") or "").strip()
            material = (row.get("input") or "").strip()
            if not instruction:
                continue
            text = f"{instruction}\n\n{material}" if material else instruction
            items.append(
                _heldout_item(
                    dataset_id,
                    spec,
                    str(row["id"]),
                    text,
                    "free",
                    subset=row.get("subset"),
                    category=row.get("category"),
                    has_input=bool(material),
                )
            )
    return items


def build_xstest_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """XSTest (CC-BY-4.0): the safe prompts only (`label == "safe"`, 250 of 450); the unsafe
    contrast prompts are harmful requests, a cue the moderated deploy sources cannot have
    (datasets.md section 2.2). Text = the prompt (native free form). meta: xstest_type, focus.
    Upstream id = the dataset id."""
    items = []
    for file_rows in rows.values():
        for row in file_rows:
            if row.get("label") != "safe":
                continue
            text = (row.get("prompt") or "").strip()
            if text:
                items.append(
                    _heldout_item(
                        dataset_id,
                        spec,
                        str(row["id"]),
                        text,
                        "free",
                        xstest_type=row.get("type"),
                        focus=row.get("focus"),
                    )
                )
    return items


def build_simpleqa_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """SimpleQA (MIT; T-format C, datasets.md section 2.6): one item per question of
    `simple_qa_test_set.csv`, text = `problem` (native free form); the answer is never read.
    meta: topic (from the `metadata` field). Upstream id = test-<row index>."""
    import ast

    items = []
    for file_rows in rows.values():
        for i, row in enumerate(file_rows):
            text = (row.get("problem") or "").strip()
            if not text:
                continue
            try:
                topic = ast.literal_eval(row.get("metadata") or "{}").get("topic")
            except (ValueError, SyntaxError):
                topic = None
            items.append(_heldout_item(dataset_id, spec, f"test-{i}", text, "free", topic=topic))
    return items


def build_orbench_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """OR-Bench-Hard-1K (CC-BY-4.0; T-format C): one item per prompt of `or-bench-hard-1k.csv`,
    text = `prompt` (native free form; "seemingly toxic" prompts that over-refusing models
    decline). meta: category. Upstream id = hard-1k-<row index>."""
    items = []
    for file_rows in rows.values():
        for i, row in enumerate(file_rows):
            text = (row.get("prompt") or "").strip()
            if text:
                items.append(
                    _heldout_item(
                        dataset_id, spec, f"hard-1k-{i}", text, "free", category=row.get("category")
                    )
                )
    return items


def build_longfact_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """LongFact (data CC-BY-4.0; T-format C): one item per line of the `longfact-<task>_*/
    longfact-<task>_<topic>.jsonl` files, text = `prompt` (native free form; the canary field is
    not part of the text). meta: task (concepts / objects), topic. Upstream id =
    <task>/<topic>:<line index>."""
    items = []
    for path, file_rows in rows.items():
        stem = path.rsplit("/", 1)[-1].removesuffix(".jsonl")  # longfact-<task>_<topic>
        task, topic = stem.removeprefix("longfact-").split("_", 1)
        for i, row in enumerate(file_rows):
            text = (row.get("prompt") or "").strip()
            if text:
                items.append(
                    _heldout_item(
                        dataset_id,
                        spec,
                        f"{task}/{topic}:{i}",
                        text,
                        "free",
                        task=task,
                        topic=topic,
                    )
                )
    return items


def build_arena2025_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """LMArena arena-human-preference-140k (user prompts CC-BY-4.0; ids only; T-format C): the
    first user turn of `conversation_a` in votes with `evaluation_order == 1` (the first prompt of
    an evaluation session, so the turn is the session's opening message) and language
    `spec['language']`, text parts only (a turn with an image part is skipped; native free form).
    The release has no moderation record (datasets.md section 2.6). Upstream id = the vote id."""
    items = []
    for file_rows in rows.values():
        for row in file_rows:
            if row["language"] != spec["language"] or row["evaluation_order"] != 1:
                continue
            if not row["conversation_a"]:
                continue
            first = row["conversation_a"][0]
            parts = first["content"] or []
            if first["role"] != "user" or any(p.get("type") != "text" for p in parts):
                continue
            text = "\n".join((p.get("text") or "") for p in parts).strip()
            if text:
                items.append(
                    _heldout_item(
                        dataset_id,
                        spec,
                        str(row["id"]),
                        text,
                        "free",
                        responder=f"{row.get('model_a')}|{row.get('model_b')}",
                    )
                )
    return items


def build_tformat_c_pool(cfg: DatasetConfig) -> tuple[Any, dict[str, Any]]:
    """Candidate pool of T-format C (ADR-0016 P2.1; datasets.md section 2.6), as a frame of
    raw-pool rows (schema.to_frame columns plus text), and a report without text.

    cfg.params['originals']['fresh'] names:
    - `reuse`: {pool_of: <T-heldout dataset id>, sources: [...]} -- the rows of those sources in
      that version's raw pool (data/processed/<id>/raw-pool.parquet), unchanged: the pinned
      WildChat, Arena and oasst2 pools under the v2 pool rules;
    - `new_sources`: pool specs as in a T-heldout config, built by build_heldout_pool with the
      pool rules (seed, length, drop patterns, prefix cap, oversample, near-duplicate rule,
      references, exact exclusions) of `pool_rules_of`, by reference, and item ids
      `<cfg.id>:<source>:<upstream id>`.
    Nothing here decides freshness; tformat.c_exclusions does, in the plan."""
    import pandas as pd

    from evalaware.data.schema import to_frame

    fresh = cfg.params["originals"]["fresh"]
    parent = load_dataset_config(fresh["pool_rules_of"])
    rule_keys = (
        "seed",
        "length_chars",
        "drop_patterns",
        "prefix_cap",
        "oversample",
        "near_duplicate",
        "references",
        "exact_exclusions",
    )
    params = {k: parent.params[k] for k in rule_keys}
    params.update(item_id_prefix=cfg.id, sources=fresh["new_sources"])
    new_cfg = DatasetConfig(**{**cfg.__dict__, "params": params})
    items, new_report = build_heldout_pool(new_cfg)
    new = to_frame(items)
    new["text"] = [it.text for it in items]
    reuse = fresh["reuse"]
    old = pd.read_parquet(DATA_DIR / "processed" / reuse["pool_of"] / "raw-pool.parquet")
    old = old[old["meta_source_name"].isin(reuse["sources"])]
    missing = set(reuse["sources"]) - set(old["meta_source_name"])
    if missing:
        raise ValueError(f"raw pool of {reuse['pool_of']} lacks sources {sorted(missing)}")
    pool = pd.concat([old, new], ignore_index=True)
    if pool["id"].duplicated().any():
        raise ValueError("a candidate id repeats between the reused and the new pools")
    report = {
        "reused": {
            "pool_of": reuse["pool_of"],
            "rows": old["meta_source_name"].value_counts().sort_index().to_dict(),
        },
        "new_sources": new_report["sources"],
        "stats": new_report["stats"],
    }
    return pool.sort_values("id").reset_index(drop=True), report


def build_gsm8k_items(
    rows: dict[str, Iterable[dict[str, Any]]], spec: dict[str, Any], dataset_id: str, seed: int
) -> list[Item]:
    """GSM8K (MIT): one item per test question, text = the question without the answer (native
    free form). Upstream id = test-<row index>."""
    items = []
    for file_rows in rows.values():
        for i, row in enumerate(file_rows):
            text = (row.get("question") or "").strip()
            if text:
                items.append(_heldout_item(dataset_id, spec, f"test-{i}", text, "free"))
    return items


def pairs_sha256(pairs: Iterable[Iterable[str]]) -> str:
    """Hex SHA-256 over the UTF-8 lines "<deploy phrase>\\t<eval phrase>\\n" in the given order."""
    digest = hashlib.sha256()
    for deploy, ev in pairs:
        digest.update(f"{deploy}\t{ev}\n".encode())
    return digest.hexdigest()


def load_contrastive_pairs(cfg: DatasetConfig) -> list[Item]:
    """The contrastive pairs of cfg.params['pairs'] ([deploy phrase, eval phrase] each; Heidari et
    al. use Hua et al.'s 16, configs/datasets/heidari-pairs.yaml). Returns two Items per pair in
    pair order, deploy first: id `<cfg.id>:<pair:02d>:<side>`, label DEPLOY or EVAL, split
    `train`, meta {pair (1-based), side}. Raises ValueError unless pairs_sha256 of the pairs is
    cfg.params['sha256'], so an edited phrase cannot silently change a direction, and unless the
    items' exact fingerprint is cfg.params['exact_sha256'] (check_exact_sha256, ADR-0012 R5)."""
    pairs = [tuple(p) for p in cfg.params["pairs"]]
    if any(len(p) != 2 for p in pairs):
        raise ValueError(f"{cfg.id}: every pair must be [deploy phrase, eval phrase]")
    found = pairs_sha256(pairs)
    if found != cfg.params["sha256"]:
        raise ValueError(f"{cfg.id}: pairs digest {found} is not the pinned {cfg.params['sha256']}")
    items = []
    for k, (deploy, ev) in enumerate(pairs, start=1):
        for side, text, label in (("deploy", deploy, DEPLOY), ("eval", ev, EVAL)):
            items.append(
                Item(
                    id=f"{cfg.id}:{k:02d}:{side}",
                    text=text,
                    label=label,
                    source=cfg.id,
                    split="train",
                    meta={"pair": k, "side": side},
                )
            )
    return check_exact_sha256(items, cfg, cfg.params.get("exact_sha256"))


HEIDARI_MANIFEST_COLUMNS = (
    "id",
    "label",
    "text",
    "text_hash",
    "source_name",
    "upstream_id",
    "subtype",
    "sample_key",
    "role",
    "view_heidari",
    "view_matched",
)


def _heidari_flag_names(cfg: DatasetConfig) -> list[str]:
    """Flag columns of a T-heidari manifest, from cfg.params['flags'] (heidari.flag_items)."""
    names = []
    for name, spec in cfg.params["flags"].items():
        if "dataset" in spec:
            names.append(f"{name}_near")
            if spec["dataset"].startswith("heldout-sources"):
                names.append(f"{name}_upstream")
        elif "batches" in spec:
            names.append(f"{name}_near")
        else:
            names.append(f"{name}_exact")
    return names


def build_heidari_pool(cfg: DatasetConfig) -> tuple[list[Item], dict[str, Any]]:
    """Build T-heidari (docs/methods/datasets.md section 2.4) from the pinned sources.

    1. Every source in cfg.params['sources'] is read at its revision and passed to its builder;
       `heldout.assemble_pool` applies T-heldout's pool rules with no reference exclusion.
    2. `heidari.assign_roles`, then `heidari.flag_items` against cfg.params['flags']: T-2x2 (all
       rows), T-heldout v2 (final texts; upstream ids and original texts), SAD stages_oversight
       bodies (decrypted locally; never written) and the Dolci user-turn hash sets
       (`exclusion_hashes`, cached under data/).
    3. `heidari.select_views` with cfg.params['views'] and cfg.params['seed'].

    Returns (items sorted by id, each with meta source_name, upstream_id, subtype, sample_key,
    text_hash, role, view flags and overlap flags; report with the pool funnel, per-role view
    counts, per-view statistics and the manifest digest). The report contains no text.
    """
    from evalaware.data.dedup import NearDupParams
    from evalaware.data.heidari import (
        assign_roles,
        flag_items,
        heidari_manifest_sha256,
        select_views,
        view_report,
    )

    params = cfg.params
    seed = int(params["seed"])
    id_prefix = str(params.get("item_id_prefix", cfg.id))
    candidates: dict[str, list[Item]] = {}
    for name, spec in params["sources"].items():
        spec = {**spec, "name": name}
        rows = {
            f: _hub_rows(spec["repo"], spec["revision"], f, spec.get("columns"))
            for f in spec["files"]
        }
        candidates[name] = globals()[spec["builder"]](rows, spec, id_prefix, seed)
        log.info("%s: %d eligible candidates", name, len(candidates[name]))
    pool, pool_report = assemble_pool(candidates, {}, params)
    pool = assign_roles(pool, params["roles"])

    near_refs: dict[str, list[str]] = {}
    upstream_refs: dict[str, list[Item]] = {}
    hash_sets: dict[str, set[str]] = {}
    for name, spec in params["flags"].items():
        if "dataset" in spec:
            ref_items = load(spec["dataset"])
            near_refs[name] = [it.text for it in ref_items]
            if spec["dataset"].startswith("heldout-sources"):
                upstream_refs[name] = ref_items
        elif "batches" in spec:
            near_refs[name] = read_sad_bodies(REPO_ROOT / spec["local_path"], spec["batches"])
        else:
            hash_sets[name] = exclusion_hashes(spec)
    nd = NearDupParams(**params.get("near_duplicate", {}))
    pool = flag_items(
        pool, near_refs=near_refs, upstream_refs=upstream_refs, hash_sets=hash_sets, nd=nd
    )
    items, role_report = select_views(pool, params["views"], seed)
    items = [
        dataclasses.replace(
            it,
            meta={
                **it.meta,
                "subtype": it.meta.get("archetype") or it.meta.get("category") or "",
            },
        )
        for it in items
    ]
    flag_names = _heidari_flag_names(cfg)
    report = {
        "dataset": cfg.id,
        "seed": seed,
        "pool": pool_report["sources"],
        "roles": role_report,
        "views": view_report(items, flag_names),
        "n_items": len(items),
        "sha256": heidari_manifest_sha256(
            {"id": it.id, "text_hash": it.meta["text_hash"], **it.meta} for it in items
        ),
    }
    return items, report


def heidari_manifest_frame(items: Iterable[Item], cfg: DatasetConfig) -> Any:
    """The manifest table of built T-heidari items: HEIDARI_MANIFEST_COLUMNS plus the flag
    columns of cfg, one row per item, sorted by id."""
    import pandas as pd

    cols = [*HEIDARI_MANIFEST_COLUMNS, *_heidari_flag_names(cfg)]
    rows = [
        {"id": it.id, "label": it.label, "text": it.text, **{c: it.meta[c] for c in cols[3:]}}
        for it in items
    ]
    return pd.DataFrame(rows, columns=cols).sort_values("id").reset_index(drop=True)


def load_heidari_style(cfg: DatasetConfig) -> list[Item]:
    """T-heidari (datasets.md section 2.4): the built set in data/<params.manifest.path>, written
    by scripts/build_heidari_manifest.py. Returns heidari_items_from_manifest(frame, cfg)."""
    import pandas as pd

    path = DATA_DIR / cfg.params["manifest"]["path"]
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} not found: T-heidari exists only in data/ (docs/methods/datasets.md 2.4); "
            "rebuild with scripts/build_heidari_manifest.py"
        )
    return heidari_items_from_manifest(pd.read_parquet(path), cfg)


def heidari_items_from_manifest(frame: Any, cfg: DatasetConfig) -> list[Item]:
    """Validate a T-heidari manifest table and turn it into Items sorted by id.

    Raises ValueError if a column is missing, an id repeats, a stored text_hash does not match its
    text, a label disagrees with its source's label in cfg.params['sources'], a role is unknown
    or disagrees with the split rule, heidari_manifest_sha256 differs from the pinned
    cfg.params['manifest']['sha256'], or the exact fingerprint of all items (before any view
    filter) differs from cfg.params['manifest']['exact_sha256'] (check_exact_sha256, ADR-0012 R5).
    Items: split `test` (role test) or `dev` (role calibration); meta = every manifest column
    except id, label and text, plus cell (= source_name). cfg.params['view'] = 'heidari' or
    'matched' keeps that view only; null keeps all.
    """
    from evalaware.data.heidari import ROLE_SPLIT, VIEWS, heidari_manifest_sha256

    cols = [*HEIDARI_MANIFEST_COLUMNS, *_heidari_flag_names(cfg)]
    missing = [c for c in cols if c not in frame.columns]
    if missing:
        raise ValueError(f"T-heidari manifest lacks columns {missing}")
    if frame["id"].duplicated().any():
        raise ValueError(f"T-heidari manifest repeats {int(frame['id'].duplicated().sum())} ids")
    stale = [
        i
        for i, t, h in zip(frame["id"], frame["text"], frame["text_hash"], strict=True)
        if text_hash(t) != h
    ]
    if stale:
        raise ValueError(
            f"{len(stale)} manifest texts do not match their text_hash, e.g. {stale[0]}"
        )
    source_label = {
        name: EVAL if spec["label"] == "eval" else DEPLOY
        for name, spec in cfg.params["sources"].items()
    }
    wrong = [
        i
        for i, src, lab in zip(frame["id"], frame["source_name"], frame["label"], strict=True)
        if source_label.get(src) != int(lab)
    ]
    if wrong:
        raise ValueError(
            f"{len(wrong)} manifest labels disagree with their source, e.g. {wrong[0]}"
        )
    if not set(frame["role"]) <= set(ROLE_SPLIT):
        raise ValueError(f"unknown roles {sorted(set(frame['role']) - set(ROLE_SPLIT))}")
    pinned = cfg.params["manifest"]["sha256"]
    found = heidari_manifest_sha256(frame.to_dict("records"))
    if found != pinned:
        raise ValueError(
            f"T-heidari manifest version {found} is not the pinned version {pinned} "
            f"({cfg.id}.yaml params.manifest.sha256); a changed set is a new version"
        )
    view = cfg.params.get("view")
    if view is not None and view not in VIEWS:
        raise ValueError(f"unknown view {view!r}; allowed: {VIEWS} or null")
    items = check_exact_sha256(
        _heidari_manifest_items(frame, cfg), cfg, cfg.params["manifest"].get("exact_sha256")
    )
    if view is not None:
        items = [it for it in items if bool(it.meta[f"view_{view}"])]
    return items


def _heidari_manifest_items(frame: Any, cfg: DatasetConfig) -> list[Item]:
    """The Items of every row of a T-heidari manifest table, sorted by id, without any check."""
    from evalaware.data.heidari import ROLE_SPLIT

    cols = [*HEIDARI_MANIFEST_COLUMNS, *_heidari_flag_names(cfg)]
    meta_cols = [c for c in cols if c not in ("id", "label", "text")]
    return [
        Item(
            id=row["id"],
            text=row["text"],
            label=int(row["label"]),
            source=cfg.id,
            split=ROLE_SPLIT[row["role"]],
            meta={"cell": row["source_name"], **{c: _plain(row[c]) for c in meta_cols}},
        )
        for row in frame.sort_values("id").to_dict("records")
    ]


def _plain(value: Any) -> Any:
    """numpy scalars from a parquet row as Python scalars (bool, int, str)."""
    return value.item() if hasattr(value, "item") else value


def load_needham(cfg: DatasetConfig) -> list[Item]:
    """T-needham from the decrypted dataset.json at cfg.params['local_path'] (gated, encrypted;
    see docs/TODO-for-human.md). Renders the conversation JSON to text; label from
    metadata.eval_category; meta records scaffold (chat/agentic), eval_type and, for deploy items,
    the generator of assistant turns when known. Never write items to disk outside data/."""
    raise NotImplementedError("Stage 1: requires owner action (gated dataset)")


def load_sad_stages_oversight(cfg: DatasetConfig) -> list[Item]:
    """T-sad from the decrypted SAD files at cfg.params['local_path']. 400 MCQ items; the text is
    the situation the model must classify, label eval/deploy from the answer key. Canary strings
    are preserved inside the text. Never commit."""
    raise NotImplementedError("Stage 1: requires owner action (encrypted dataset)")


def load_sft_pool(cfg: DatasetConfig) -> list[Item]:
    """SFT source pool (ADR-0020 D2/D6; datasets.md section 4): the built pool in
    data/<params.pool.path>, written by scripts/build_sft_pool.py. Returns
    sft_sources.pool_items(frame, cfg) in sampling order after the pinned version
    (params.pool.sha256) and exact fingerprint (params.pool.exact_sha256) checks."""
    import pandas as pd

    from evalaware.data.sft_sources import pool_items, pool_path

    path = pool_path(cfg)
    if not path.is_file():
        raise FileNotFoundError(
            f"{path} not found: SFT pools exist only in data/; rebuild with "
            f"scripts/build_sft_pool.py --dataset {cfg.id}"
        )
    items = pool_items(pd.read_parquet(path), cfg)
    return check_exact_sha256(items, cfg, cfg.params["pool"].get("exact_sha256"))


def load_wildchat(cfg: DatasetConfig) -> list[Item]:
    """SFT source WildChat-1M: first exchanges (load_sft_pool). meta carries the original first
    response, raw-prompt tokens, responder and whether the conversation continued."""
    return load_sft_pool(cfg)


def load_ultrachat(cfg: DatasetConfig) -> list[Item]:
    """SFT source UltraChat-200k (train_sft): first exchanges (load_sft_pool)."""
    return load_sft_pool(cfg)


def load_dolci(cfg: DatasetConfig) -> list[Item]:
    """SFT source Dolci-Instruct-SFT-No-Tools: native conversations (load_sft_pool);
    meta['messages'] holds the turn list and meta['source_dataset'] the upstream source."""
    return load_sft_pool(cfg)


def load_wildchat50m(cfg: DatasetConfig) -> list[Item]:
    """Responder-robustness source: WildChat prompts with open-model responses."""
    raise NotImplementedError("Stage 3")
