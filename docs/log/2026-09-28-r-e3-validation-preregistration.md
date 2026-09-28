# 2026-09-28: R-E3 validation pre-registration and built-set pre-flight

**Who:** Codex (GPT-6)
**Scope:** R-E3 plan session; EXP-014; ADR-0015/0016 P2.2/P2.6/A4

## What was done

- Read STATUS, the Stage 2 measurement/readiness clauses, REGISTRY, ADR-0015/0016 and the extraction review. Reserved EXP-014 before creating its folder. The [experiment README](../../experiments/EXP-014-s2-tformat-validation/README.md) freezes the validation rule, readouts, diagnostic scope, costs, prerequisite checks and independent R-E4 procedure.
- Added strict validation config and thin, separate pre-flight/run commands. Package code implements the orchestration using the reviewed estimators/readout builders. The run checks a byte inventory of package code, scripts, configs, lockfile, manifests, caches/sidecars/bindings and archive inputs before using C. It repeats archive agreement against saved item scores and the original summary, and legacy spot re-extraction, before any C score. Existing tolerances are retained, not tightened or relaxed.
- Packaged the R-E2 offline T-2x2 reconstruction: cached pinned parquet files, the existing builder, and the exact Item fingerprint. The default Hub loader and dataset identities are unchanged. Checked pinned weight shards and required tokenizer files locally; no download or new extraction was performed.
- Ran the permitted model-free D/C counts, precision and length checks; D directional-null length diagnostic; D-only package TF-IDF format/ladder proxies; A4's fixed-parameter normal-noise calculations on D's actual ratios, including N5's converse. The complete aggregate report and its digest are in EXP-014. Every new extraction NPZ/sidecar digest matches the reviewed build log; each legacy NPZ matches its binding.
- Added numerical and synthetic end-to-end tests: expected-win weighting, paired intervals, directional lengths, C surface-scoring rejection, offline identity enforcement, archive tolerance and original-summary schema, single-use outputs, and admission failure stopping before C. Synthetic orchestration covers raw controls, random directions, fixed transport, chat, source diagnostics and final branch/report wiring. No real checkpoint score was used by these tests.

## Why

STATUS Next step 1 and the extraction review assign R-E3 a complete pre-registration and runner, not only a census. The accepted chronology rules out new D checkpoint scoring after C's build; A4.1 expressly permits reporting the chance probability as unestimated. The new entry points make that boundary explicit and remove the temporary loader adapter from the future run procedure.

## Outcome

**R-E3 complete; endpoint validation pending R-E4.** C passes the built-set gates; the D surface checks show headroom and control sensitivity without establishing checkpoint performance. No structurally unreachable or forced branch was found. The pure-length model confirms that W_lb is not length-invariant and that N5's attribution concern remains; its exact conditional values, intervals, counts and limits live in the EXP-014 README. No rule, margin, threshold, source, manifest or frozen result changed.

No D/C checkpoint score was read or computed. Archived model scores/summary were only byte-hashed, not decoded. A4.1 remains unestimated; no post-hoc chance-rate threshold was added. R-E4 was not launched, and no paid compute, rewrite or training ran.

During development, the first pre-flight attempt exposed a selective-cache validation mismatch: only last_token was loaded while both positions were requested. The corrected reader validates the requested primary position; the future legacy spot still checks both positions and all layers. A second local-readiness check requested an entire Hub snapshot, including unused repository files; it now resolves the pinned cached config and checks the actual weight shards/tokenizer files. Neither issue changed any input or scientific quantity. Final pre-flight outputs are immutable; earlier attempts/calculations stayed in system temporary storage.

Verification at close: `make check` passes (346 tests, Ruff lint and formatting), including the synthetic/numerical tests above. The pre-flight and all committed reports contain aggregates and hashes only, with no restricted text or heavy array.

## Open questions / follow-ups

- R-E4 follows EXP-014 without code changes, records its git hash before comparisons and stops on any failed prerequisite. Its outcome goes to the Results decision table, Conclusion, REGISTRY and STATUS. A run error does not authorise repair-and-rescore inside that run session.
- R-E5 follows validation only through the accepted branch. N5's Stage 2 attribution wording, seed-power readiness, R-F and R-G remain separate work. The conditional A4 share is not a new correction rule.
- The existing archive/cache backup remains an owner action in TODO; it does not block this pre-registration. No new owner choice is needed for R-E4's frozen protocol. The owner's count-only full-review deferral remains in force.
