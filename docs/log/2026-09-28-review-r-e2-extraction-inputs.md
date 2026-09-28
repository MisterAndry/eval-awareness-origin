# 2026-09-28: Review R-E2 extraction inputs

**Who:** Codex (GPT-6)
**Scope:** cold review of `1d38afb..99cc9fc`: owner deferral `32f67e6` and extraction build `99cc9fc`; no experiment run

## What was done

- Starting working tree was clean. Inspected both commits, the accepted ADR-0015/0016 inventory and R-E3 requirements, research-plan readiness clauses, TODO and the preceding two review outcomes. The owner's count-only deferral remains in force.
- Rebuilt the fit Items offline from the six parquet files at the pinned Hub revision, using `build_devbunova_items` and `check_exact_sha256`. Loaded C through its pinned package loader. Verification code stayed in `/private/tmp/review-re2-extraction/`; no model inference or scoring was performed.
- Recomputed SHA-256 and sizes of all seven NPZ files and their seven sidecars against the [build log](2026-09-28-r-e2-extraction-inputs.md). Used `load_validated` for item order, labels, model/tokenizer revisions, rendering and exact input fingerprints. Checked the 66 array keys per cache and both L16 positions for finite float16 values and `(n, 4096)` shape. Recomputed prompt token lengths with the pinned tokenizers and package rendering function, offline.
- Clarified STATUS Next step 1: R-E3 needs the validation EXP, runner and tests as well as the built-set pre-flight. ADR-0016 P2.6 placed optional D checkpoint scoring before C's build; it was not done. A4.1 therefore remains unestimated, as expressly permitted by A4, rather than authorising new checkpoint scoring during R-E3. D-only surface-proxy checks remain required.
- Inspected the complete tracked diff: documentation only, no dataset text, restricted item, token, private endpoint or heavy artifact added. The only tracked entries under data/artifacts are their READMEs and the samples placeholder. No experiment row, frozen result, threshold or manifest changed.

## Why

The extraction build supplies inputs for independent validation. Its acceptance requires exact identities and reproducible files, without opening the confirmation scores. The hand-off must preserve the accepted chronology of development scoring and distinguish a completed extraction inventory from a validated endpoint.

## Outcome

**Verdict: good.** All seven caches and all fourteen file hashes match the build record. The reconstructed fit has 5,733 Items and fingerprint `3a4cbf3d7b051cd1209d88aa9c996d3874dc29a98c0f1faddbcf288df5f9ecb5`; C has 4,409 Items and fingerprint `23f3a0e9ee69c1563c181301d2a4fb9677e714f257556ff7e262e0fe129ddc1a`, loaded under manifest version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`. The seven NPZ files total 18,118,850,092 bytes. C/raw's maximum is 432 tokens for each checkpoint; C/fit chat maxima are 468/393 for Instruct-SFT and 488/413 for Think-SFT. No input exceeds 1,024 tokens. These are deterministic identity and input censuses, not effect estimates; sampling intervals and model-score seeds do not apply (fit split seed 0).

Independent checks confirm the input inventory, not the correctness of newly rerun model inference: no extraction was repeated, and numerical finiteness was inspected only at both L16 positions, not every layer. Hash checks cover each complete file. No D/C checkpoint score was read or computed. The diff and artifact inventory are consistent with the reported absence of C scoring, but cannot prove the absence of an unrecorded computation. No new literature or external-code claim required verification. `make check` passes: 337 tests, Ruff checks and formatting. The offline fit reconstruction is a documented, identity-preserving workaround; no loader or pin changed.

Scientifically, the endpoint remains unvalidated. R-E3 can proceed with its required model-free and D surface-proxy checks; R-E4 alone supplies the confirmation result. No cross-experiment interpretation or new Stage-level decision arose. Both preceding reviews were good.

Full review: deferred (owner declined the count-only trigger on 2026-09-28; no distinct trigger).

## Open questions / follow-ups

- Owner: back up the diagnostic archive and seven new caches with sidecars, then record scope and checksum verification in TODO. This does not block R-E3.
- Next: R-E3 under STATUS Next step 1. Any missing runner/loader prerequisite prevents a run-ready claim. Keep the existing N5 wording issue for resolution before Stage 2 pre-registration.
