# 2026-09-23: R-C, exact input fingerprints and cache identity (ADR-0012 R5)

**Who:** Claude Code (Opus 5.5)
**Scope:** `evalaware.data` (schema, loaders), `evalaware.activations` (cache, extract), `probes.ladder`, the extraction, probe, LPO and pair-direction scripts, new `scripts/bind_legacy_caches.py`, six dataset configs, `methods/datasets.md` §2.5, `methods/probes.md` §1, glossary, tests. No experiment run, no score of any model computed or read, no result, experiment README, `.npz` or sidecar changed; no binding file written under `artifacts/`.

## What was done

Build session per ADR-0012 "Repair plan", row R5, and the session R-C of "Sessions, in order". The owner had already compared the T-heldout manifests with the backups ("same", `docs/TODO-for-human.md`). This session re-hashed the local files: v2 `e47b9c72…` and v1 `62e3ff83…`, as recorded in the TODO item.

1. **Exact input fingerprint.**
   - `schema.exact_items_sha256`: SHA-256 over the sorted canonical-JSON lines `[id, text, label, source, split, meta]` of the loaded Items.
   - `loaders.check_exact_sha256` refuses a mismatch, and also a config with no pin; the error names the fingerprint found.
   - Wired into every loader of a pinned set: T-heldout v1/v2, T-heidari (all rows, before the view filter), the Heidari pairs and both T-2x2 variants.
   - The six values are pinned as `exact_sha256` next to the unchanged canonical `sha256` / revision and listed in `methods/datasets.md` §2.5.
   - `loaders.dataset_identity` gives {id, version, exact_sha256} for cache records.
2. **Identity record on extraction.** `cache.identity_record` holds:
   - the dataset (id, version, pinned exact fingerprint, subset, fingerprint of the extracted items, n);
   - the model (id, repo, revision, dtype) and the tokenizer (repo, revision);
   - the rendering (template, max length, padding and truncation side, now named constants in `extract.py`);
   - the readout (positions, layers), batch size and commit.

   `scripts/extract_activations.py` writes it into the sidecar (`ActivationStore.identity`). The old `meta` block is unchanged.
3. **One validator.** `cache.validate_store` / `load_validated` check, in this order:
   - ids in order, then labels, then the requested positions;
   - every field of `expected_identity`, from the runner's items, model config, template and probe max length. Batch size, layers and commit are recorded only.

   Readers that now use it:
   - `run_probe_experiment._store`, for the cross-set and in-distribution paths; it takes the probe config;
   - `probes.ladder.cache_loader`, which now takes the items rather than ids, plus the model configs and max length. The LPO and pair-direction runners use it.

   A mismatch raises `CacheIdentityError` (a `ValueError`).
4. **Legacy bindings.** `cache.bind_legacy_cache` and `scripts/bind_legacy_caches.py` (`--model/--dataset` or `--all`, optional `--out-dir`).
   - Before writing, they check the sidecar's model id, repo, revision and dtype, its dataset, template and subset against the path, the ids in order, and the stored labels.
   - They write `<name>.binding.json` marked "attested post hoc", with the rebuilt identity record, the sidecar SHA-256 and the `.npz` size and SHA-256.
   - They never overwrite a binding and never edit the `.npz` or sidecar (a test checks the bytes).
   - The validator falls back to the binding only when the sidecar has no record. It refuses a binding whose sidecar hash or `.npz` size changed.
   - `ActivationStore.save` refuses to write over a bound legacy cache.

## Verification

**The review's counterexamples now fail to load.** The copies of the pinned v2 frame are built in memory (`tests/test_heldout.py::_review_counterexamples`): a case swap, a text with a newline collapsed to spaces, and one flipped format. None changes a stored `text_hash` or `manifest_sha256`, and the test asserts both. Each is now refused with "exact input fingerprint". The same holds on a synthetic manifest, and for T-heidari: a case swap, or a flipped overlap flag, in both the full set and the `matched` view. For T-2x2, three changes under the same revision are refused: a case swap, collapsed newlines, and one cell's format remapped.

**Tests that fail at `f3118c1`.** New tests were run in a scratchpad worktree of `f3118c1` against its code, with the local `data/` (`--tb=line`). Every one fails:

| Test | Failure at `f3118c1` |
|---|---|
| `test_heldout.py::test_review_counterexamples_on_the_pinned_v2_manifest_fail_to_load` | `DID NOT RAISE`: the three counterexamples load from the real v2 manifest (the review's finding) |
| `test_heidari.py::test_contrastive_pairs_require_the_exact_fingerprint` | `DID NOT RAISE` (no exact pin required) |
| `test_heldout.py::test_review_counterexamples_fail_to_load`, `test_heidari.py::test_heidari_manifest_loader_refuses_changes_the_canonical_digest_ignores`, `test_data.py::test_devbunova_loader_refuses_rows_that_differ_from_the_pinned_items` | `ImportError` (`exact_items_sha256`) |
| `test_heldout.py::test_every_pinned_set_pins_an_exact_fingerprint_next_to_its_version` (6 sets) | `AttributeError` (`dataset_identity`) |
| `test_pair_direction.py::test_cache_loader_reorders_and_validates_the_cache` | `ImportError` (`CacheIdentityError`) |
| `tests/test_cache.py` (all 20: fingerprint, parsing, identity record, 10 refused changes, legacy without binding, binding, binding refusals, save guard, binding script, extraction script, runner `_store`) | collection `ImportError` (`CacheIdentityError`) |

The collection error hides how `f3118c1` behaves. A scratchpad script (`old_readers.py`) therefore ran the old readers directly. `run_probe_experiment._store` accepted a cache after both texts and one label had changed under the same ids. `ladder.cache_loader` accepted it too, because it checked the revision only.

**Existing tests edited** (contract changes, not behaviour loosened):
- `test_cross_set.py`: the fake `_store` takes the new `probe_cfg` argument.
- `test_data.py::test_devbunova_loader_maps_cells_and_splits` pins its synthetic rows' fingerprint. `test_devbunova_clean_variant_changes_text_not_splits` also excludes `exact_sha256` when it compares the two configs, because the fingerprint changes with the text by design.
- `test_heidari.py::_cfg_with` and `test_heldout.py::_manifest_fixture` pin the fixture's fingerprint. `_cfg_with` without a frame now leaves `exact_sha256` unset.
- `test_pair_direction.py`: the synthetic loader takes items. The old `test_cache_loader_reorders_and_checks_revision` became `…_validates_the_cache`: it checks revision, text and item set, and it drops the subset request, which no runner makes.

**Engineering checks** (scratchpad only; no model score computed):
- `load()` of all six pinned sets passes. Two runs in separate processes gave the same fingerprints.
- `scripts/bind_legacy_caches.py --all --out-dir <scratchpad>` bound all **57** legacy caches (79 s, 97 GB hashed) with no failure. Ids, labels, model revisions, dtype, template and subset all matched.
- Each of the 57 bindings equals `expected_identity` for the current items, model configs and probe max length (1 024): 0 mismatches.
- No file under `artifacts/activations/` was created or modified.
- `make check`: 261 passed, lint and format clean.

## Deviations from the ADR text (all label-blind; no score read)

1. **The fingerprint covers every Item field**, not a hand-picked list of "fields used downstream". This is a superset, and it cannot miss a field that a later runner starts reading.
2. **Exact pins for all six pinned sets.** The ADR names T-heldout v1/v2, T-heidari and T-2x2. The Heidari pairs got one too, so that every loader follows one rule.
3. **`cache_loader` takes items and requires the cache's full item set.** Before, it accepted any subset of ids. No runner requested a subset.
4. **Bindings for the real caches are not written in this session.** The ADR assigns that to R-D ("Legacy caches read here get their binding files"). The dry run above shows the script binds all 57 as they are.
5. **Tokenizer revision = model revision.** `extract_residual` loads the tokenizer from the model repo at the model revision, so the record states both, and the validator compares both.

## Why

STATUS Next step 1: R-C under ADR-0012 (accepted, option 1). R-A and R-B are done and reviewed; the backup comparison was answered "same".

## Outcome

- R5 is repaired. Loaders check an exact input fingerprint next to the unchanged versions. New extractions write identity records. Every cache reader validates ids, labels and identity. Legacy caches are readable only through a checked, post-hoc binding.
- The review's counterexamples now fail to load, and the new tests fail at `f3118c1`.
- Version identities (`5de33831…`, `ea2f816e…`, `26830144…`, the pairs digest, the T-2x2 revision) did not change.

## Open questions / follow-ups

- **R-D must first bind the legacy caches** (`uv run python scripts/bind_legacy_caches.py --all`, about 80 s). Until then the probe, LPO and pair-direction runners refuse them with the binding command. After binding, the regression runs should show the reader line "binding (post hoc)". Any difference in old fields stops R-D, as the ADR says.
- **EXP-006 pre-run code note (R-D) should also list:**
  - that the Llama caches EXP-006 extracts will carry identity records;
  - that every reader validates them;
  - that loaders check `exact_sha256`.

  None of these changes a number.
- **A later pre-registration that reuses a legacy cache** (EXP-003, Qwen3-1.7B) states its spot re-extraction and tolerance. The binding alone does not re-derive activations.
- **T-heidari's fingerprint** was pinned on the local file without a backup comparison; the set is regenerable (datasets.md §2.4).
- **Scratchpad worktree** of `f3118c1` was removed at the end of the session.
