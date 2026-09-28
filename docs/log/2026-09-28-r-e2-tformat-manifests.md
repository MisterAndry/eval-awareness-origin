# 2026-09-28: R-E2 build session, T-format D and C manifests

**Who:** Codex (GPT-6)
**Scope:** R-E2 manifest builds under ADR-0016; no experiment or checkpoint scoring

## What was done

- Added a raw-prompt token check before pair acceptance. It uses the pinned `olmo3-7b-base` tokenizer through the activation extraction tokenisation path and the 1 024-token maximum in `configs/probe/default.yaml`. A rendering above the limit is excluded, and its format or null pair survives only if its required renderings remain. Added a boundary and pair-loss unit test.
- Ran `scripts/build_tformat_manifest.py` on the pinned D and C plans and the saved rewrite/filter cache. Pinned each manifest version and exact input fingerprint in its dataset config. The loader accepted both pinned manifests and their pair tables.
- Kept every planned original in the final SFT exclusion lists, including originals whose pairs did not survive; added accepted rendering hashes. This corrects the earlier manifest writer, which would have replaced the plan-time original superset with only accepted originals. The rule is label-blind and implements `datasets.md` §2.6 item 7.
- Recorded the sizes, gate result and set versions in [`datasets.md` §2.6](../methods/datasets.md). Added an owner backup item with file checksums in [`TODO-for-human.md`](../TODO-for-human.md).

## Why

STATUS Next step 1 required the 1 024-token check and the two manifest builds before any C score. Only final pairs after all exclusions can decide whether C needs a top-up.

## Outcome

This is a deterministic census, not a sampled estimate; there are no model-score seeds or confidence intervals. The token check covered 5 708 filtered D renderings and 5 711 filtered C renderings, excluded zero, and found maxima of 716 and 485 tokens. D has 2 155 format pairs (eval 1 022, deploy 1 133) and 411 null pairs (eval 190, deploy 221); 267 null pairs are directional. C has 1 957 format pairs (eval 1 023, deploy 934) and 387 symmetric null pairs (eval 191, deploy 196). All seven C sources have at least 200 format pairs (minimum 217). C's worst-case precision bound is SE_max(W_m) = 0.011427, below 0.0125. Its per-label, per-source, null-pair and precision gates all pass, so no top-up is needed. Per-source counts, both version digests and exact fingerprints are in `datasets.md` §2.6.

The loader read 4 830 D renderings and 4 409 C renderings with the pinned digests and valid pair structures. The final SFT exclusion files cover all 3 114 planned D originals and all 4 017 planned C originals, plus every accepted rendering hash. No C or W checkpoint score was computed.

## Open questions / follow-ups

- The owner backs up the rewrite cache and the built D/C directories; the action and file checksums are in `TODO-for-human.md`.
- The next R-E2 session builds the paired estimators and controls. Reviewer N7's directional null-pair choice for D and N6's test fixture belong there, as STATUS states.
