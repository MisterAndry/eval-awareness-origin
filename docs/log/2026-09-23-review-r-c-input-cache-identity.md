# 2026-09-23: review of R-C, exact input fingerprints and cache identity (ADR-0012 R5)

**Who:** Claude Code (Opus 5.5, high), `/review-step`
**Scope:** commit `1d48e0b` (build session R-C). No model score computed or read; nothing under `artifacts/` or `data/` written.

## What was done

Reviewed `1d48e0b` against ADR-0012 "Repair plan", row R5, and the session's [log](2026-09-23-r-c-input-cache-identity.md). Independent checks, all in the scratchpad:

- `make check`: 261 passed, lint clean; `git status` clean; only `artifacts/README.md`, `data/README.md` and `data/samples/.gitkeep` are tracked under `data/` and `artifacts/`. The diff contains no user text, restricted item or token.
- **Fingerprints.** `load()` of all six pinned sets, then `schema.exact_items_sha256` of the returned items. Each equals the config's `exact_sha256` and the value in `methods/datasets.md` §2.5 (T-heldout v1 `68d572e6…` n = 2 210, v2 `df6c5718…` n = 3 114, T-heidari `45da55d2…` n = 5 712, pairs `817722cf…` n = 32, T-2x2 `97a38b17…` and clean `3a4cbf3d…` n = 5 733). Canonical versions are unchanged (`ea2f816e…`, `5de33831…`, `26830144…`, `67393192…`, Hub `a50e4c98…`).
- **Provenance of the pins.** The local manifests hash to v2 `e47b9c72…` and v1 `62e3ff83…`, the values the owner compared with the backups ("same").
- **Fail at `f3118c1`.** Ran the two behavioural tests in a scratchpad worktree of `f3118c1`: `test_review_counterexamples_on_the_pinned_v2_manifest_fail_to_load` and `test_contrastive_pairs_require_the_exact_fingerprint`. Both fail with `DID NOT RAISE`, so on the old code the review's counterexamples load from the real v2 manifest. In a worktree the v2 test is *skipped* unless `EVALAWARE_DATA_DIR` points at the local `data/`, because `data/` is gitignored. A future invariant-4 check must set it, or it passes vacuously.
- **Validator on a real cache.** On a scratchpad copy of `olmo3-7b-base/heidari-pairs/raw` (the `.npz` symlinked, the sidecar copied), `load_validated`:
  - refused the cache without a binding, with the binding command in the message;
  - bound it with `bind_legacy_cache` and then accepted it;
  - refused, one change at a time: one text upper-cased, one label flipped, another model revision, `max_length` 2 048, and a sidecar edited after binding.

  The real cache directory is unchanged.
- **Legacy-binding assumptions.** Padding and truncation sides have been `left` since the first commit (`ca279bd`) and never changed. The only later change to rendering (`f1fcc85`) moved the chat-template call into `render_prompts` without changing the string. All 57 sidecars record `max_length` 1 024, from seven extraction commits. Taking the rendering fields from the current constants is therefore accurate for every legacy cache.
- **Readers.** No activation cache is read outside `load_validated` (`grep`; `item_scores.read_all_scores` reads score files, not activations).

Not checked: the 57-cache dry binding (the session's; R-D repeats it for real); `extract_activations.py` end to end on a model (no extraction in a review); the `test_cache.py` suite at `f3118c1` beyond the session's record of an `ImportError`.

## Why

STATUS Next step 1 was R-D, but R-C was unreviewed; the reviewer workflow reviews each step before the next.

## Outcome

**Verdict: excellent.** The code does what R5 asks. The session's verification claims reproduce: fingerprints, provenance, behavioural failures at `f3118c1`, and refusals on a real cache. The five deviations from the ADR text are all stricter or equal, and each is stated with its reason. No correction repeats an earlier review, so no rule change. STATUS was already accurate; only its date line and the EXP-006 bullet now say "reviewed".

Minor observations (no change needed now):

1. On read, a binding is checked against the sidecar hash and the `.npz` size; `npz_sha256` is recorded but not re-hashed, which is a reasonable cost trade-off at 97 GB. R-D can re-hash the caches it reads once, cheaply, if it wants the stronger statement.
2. The identity record has no `transformers`/`tokenizers` version. Tokenizer files are pinned by revision, but rendering and tokenisation code can change between library versions. `uv.lock` pins them for a given commit, and the record carries the commit, so this is covered indirectly.

## Open questions / follow-ups

- R-D as in STATUS Next step 1. Also run the regression with `EVALAWARE_DATA_DIR` unset in the main tree (the normal case). Any worktree-based check sets it explicitly.
