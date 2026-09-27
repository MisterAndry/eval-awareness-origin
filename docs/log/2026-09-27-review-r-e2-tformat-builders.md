# 2026-09-27: Review of R-E2's first build session (T-format builders, D's plan)

**Who:** Claude Code (Opus 5.5, high), step reviewer, fresh session started by the owner. Not independent: Opus 5.5 wrote the reviewed session.
**Scope:** commit `2453f9a`: `src/evalaware/data/tformat.py`, the changes to `rewrite.py`, `heldout_build.py` and `loaders.py`, three scripts, `tests/test_tformat.py`, `configs/datasets/t-format-d.yaml`, `methods/datasets.md` §2.6/§5.3, STATUS and the session log.

## What was done

- **Protocol (build session).** The session built what ADR-0016's inventory lists in its first row, with tests. It sent no request, ran no filter or judge and scored nothing. It wrote down five build decisions (`datasets.md` §2.6 items 1–8); each reads only ids, hashes or config values, never a label. The plan has a version digest pinned in the config. The two gaps are declared: the 1 024-token check and C's branch of `plan_partition`.
- **Contract against ADR-0016.** I read the code against part 1 "Data design" and P2.1:
  - null membership is SHA-256("0:null:<id>") as an integer mod 6, as P2.1 fixes;
  - a replicate key appends `:replicate-<r>` only for r ≥ 1, so every T-heldout key is unchanged;
  - a pair is kept only if both renderings pass;
  - on D a directional null pair always puts the v2 half in arm A (P2.1 item 4); a symmetric one uses the arm hash that §2.6 item 3 pins;
  - the precision gate matches P2.1's formula;
  - the manifest digest covers pair and null-pair ids and arms, and the loader refuses malformed pairs, wrong labels and unpinned or different digests;
  - chunk lines hold only the opaque key, the direction, the text and the options;
  - dropping the 20–2 000-character final bound follows from §5.3, which drops step 8; the bound lives in `assemble_manifest`, which T-format does not call. ADR-0016's token check replaces it and is still missing.
- **Independent recomputation** (package functions, scratchpad only): `plan_partition` on the pinned v2 manifest; my own SHA-256 membership on the manifest ids; the ledger.
  - The plan digest is `acecd47f…`, both recomputed and from the stored parquet, equal to the pin.
  - v2 halves: `paraphrase_free` 1 864, `to_benchmark` 1 250, so 1 864 `to_benchmark` and 1 250 `paraphrase_free` requests are missing.
  - Null subset: 518 (eval 248, deploy 270).
  - To send: 3 632 (eval 1 805, deploy 1 827); none of these keys is in the ledger.
  - `separated_chunks` at 40 gives 91 chunks (last three: 40, 40, 32).
  - `make check`: 309 passed; `git status` clean; nothing under `data/` or `artifacts/` tracked beyond the READMEs; test fixtures are synthetic text.
  - Not checked by me: the byte-for-byte re-rendering of the 3 114 v2 halves (I reproduced only the counts that feed it), and `build_tformat_manifest.py` and `prepare_tformat_chunks.py` end to end, which the session did not run either.
- **Edits.** A reviewer note in `datasets.md` §2.6 (N7, N8); STATUS Next points the estimator session to N7.

## Why

A build error here enters every later W. The session's counts are the only link between ADR-0016's sizing and the requests that will be sent.

## Outcome

**Verdict: excellent.** The code implements ADR-0016's data contract, every declared deviation is label-blind and written down, the plan has a pinned digest, and every count I recomputed reproduces exactly. Both gaps are declared and scheduled.

Two properties of D for later sessions (model-free, not decision-bearing; neither changes the plan):
- **N7.** 323 of D's 518 null members have a free v2 half, so their null pairs are directional. Only 195 are symmetric (eval 87, deploy 108), before yield. P2.1 does not say whether directional pairs enter d_null's denominator on D. The estimator session states it; C has only symmetric pairs.
- **N8.** On D the v2 half had one attempt for an invalid output and the new half has two. Invalid rates were higher on the deploy side, so D's per-label pair yields are not C's yields. A C size taken from D's yields says so.

**Session order.** The builder session offered the owner a choice: D's rewriting first, or C's source selection first. ADR-0016 allows both. P2.6 puts D's build before C's build; C's source selection sends nothing. `fresh_originals` keeps earlier items when a count rises, so a C size set before D's yields exist can still be raised later. No owner decision is needed. I keep STATUS's order (C's sources). That session needs neither the judge server nor any sending.

Full review: not due (5/12 step reviews since `7327a0c`, counting this one; the next session is an R-E2 build, not a gate; next gate: R-G's design ADR, the first Stage 2 pre-registration or the first run that spends Modal budget).

## Open questions / follow-ups

- The estimator session resolves N7 and writes it into `methods/probes.md` §10 next to d_null.
- The manifest-build session adds the 1 024-token check (OLMo tokenizer, both renderings) before any version is pinned.
