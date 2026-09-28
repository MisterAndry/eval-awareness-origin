# 2026-09-28: review of R-E2 T-format D/C manifests

**Who:** Codex (GPT-6), `$review-step`
**Scope:** commit `0a00108` after review `51b0dbd`; R-E2 manifest build, no experiment run

## What was done

- Read STATUS, the Stage 2 plan, ADR-0016 P2.1–P2.3, `datasets.md` §2.6, TODO, the build log and the commit diff. The starting tree had a pre-existing owner edit to `docs/TODO-for-human.md`; this review leaves it uncommitted.
- Recomputed both plan and manifest digests, exact fingerprints, loader counts, format and null pair counts, C's four gates, and the SFT exclusion superset from the local pinned artifacts using package functions. Re-tokenized every filtered rendering with the pinned model tokenizer through `token_lengths`; no checkpoint was scored.
- Recomputed the in-band length halves with `tformat.length_report`. Checked that no raw data or heavy artifact was tracked and that the reviewed diff contains no user text, benchmark item, token or private endpoint. Compared nine critical files in the owner's backup archive with local SHA-256 hashes. Ran `make check` (Ruff clean, 330 tests passed).

## Why

The previous session built the two manifests and concluded that C passes the model-free gate without a top-up. That conclusion must hold on the pinned artifacts before the estimator build uses them.

## Outcome

**Verdict: good.** The conclusions and versions reproduce. D (version `bc0a2af305e25f0464d16170ed05f993f631133f17e55d276aabacf4e0cbe3de`) has 1,022 eval and 1,133 deploy format pairs, plus 190 and 221 null pairs (267 directional). C (version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`) has 1,023 and 934 format pairs, plus 191 and 196 symmetric null pairs; its smallest source has 217 pairs. C's SE_max is 0.011427015 against 0.0125, and all four registered C gates pass. Loader counts are 4,830 D and 4,409 C renderings; the manifest and exact fingerprints match both configs. The exclusion files contain all 3,114 planned D and 4,017 planned C originals and every accepted rendering hash. The raw-prompt token check covers 5,708 D and 5,711 C filtered renderings, excludes zero, and has maxima 716 and 485 against 1,024. These are deterministic censuses, with no model-score seeds or confidence intervals. No C or W checkpoint score was computed in the reviewed step; I did not independently reconstruct the external rewrite or judge calls.

**Main finding (descriptive, not decision-bearing).** The registered W_lb rule needs 20 in-band pairs in each length-direction half of a source. D's XSTest has 77/16, and C's SimpleQA has 71/6, so W_lb omits one eval source in each partition. C's W uses all three eval sources, but W_lb uses two. This does not alter C's W size/precision gate or its version. The estimator build must report these omissions, and validation must avoid treating W and W_lb as identical source mixtures. Added the note to `datasets.md` §2.6 and the pointer to STATUS; no rule or threshold changed.

The owner's pre-existing TODO edit marks the T-format backups complete. The archive exists, and its three shared cache tables plus six D/C manifest, report and exclusion files match the local SHA-256 values in TODO. The Stage 1 diagnostic archive backup remains open. No new literature claim was made, so `docs/literature.md` did not change. No experiment row was touched.

Full review: not due (10/12 step reviews since `7327a0c`, counting this review; next gate: R-G's Stage-level design ADR, the first Stage 2 pre-registration, or the first run spending Modal budget).

## Open questions / follow-ups

- R-E2's next build session implements the paired estimators and controls, including N6's fixture, N7's directional D null-pair choice and explicit W_lb source-omission reporting (`docs/STATUS.md` Next step 1).
- The owner backs up the Stage 1 diagnostic archive. The pre-existing TODO edit is outside this review commit and remains for the owner to commit or reconcile.
