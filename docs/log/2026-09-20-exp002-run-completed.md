# 2026-09-20: EXP-002 run completed

**Who:** Codex
**Scope:** Stage 1, EXP-002

## What was done

- Confirmed the extraction loop's final log line was `LOOP COMPLETE`; the requested old PID 46679 was absent.
- Ran the registered extraction check before scoring. It checked every array in all 40 expected caches for finite values and compared batch-1 re-extractions of 16 extreme-length T-heidari items with the batch-8 caches for base/raw and Think-SFT/chat at slots 8, 16 and 32.
- Ran `scripts/run_pair_direction.py --experiment EXP-002-s1-olmo3-7b-stage-ladder --version primary` once. The scorer reproduced the frozen pre-flight and wrote `experiments/EXP-002-s1-olmo3-7b-stage-ladder/results/primary/summary.json`.
- Because branch 3 fired, compared pair order, templates, read token, slot indexing and sign with the local read-only copy of Heidari's public code at commit `8ad6a8e`. Computed the registered base-selected-slot diagnostic with the package cosine bootstrap.
- Filled the EXP-002 Results, Conclusion and Next sections, marked the experiment done in the registry, and updated STATUS. No code or pre-registered rule changed. EXP-013 was not run or scored.

## Why

EXP-002 was STATUS Next step 1. Its completed extraction loop required the README's extraction check and scoring steps. Rule (D) requires a public-code comparison before further work when branch 3 fires.

## Outcome

EXP-002 is **done, branch 3** on T-heidari v1 `268301440fc62031895a6c97a4f882ca475624f5cf92550b2a0ce3ca2e827c59` (decision test n = 946 eval + 946 deploy; one extraction per cache; bootstrap seed 0, 1 000 resamples). R2 passed: Think-SFT − base = +0.144 [0.114, 0.173]. R3 failed at the Think-SFT-selected slot: cosine gap = 0.075 [0.066, 0.092], below 0.10. R1 also failed.

The extraction check passed: all 40 cache/sidecar pairs were present, all 36 928 167 936 activation values were finite, and the minimum batch-1 versus batch-8 cosine was 0.999850, above 0.999.

The public-code comparison found no implementation mismatch. Pair text and order matched, all 5 712 Think-chain rendered prompts matched for every post-trained checkpoint, and sign and hidden-state indexing differed only as documented. Heidari's release does not identify the layer used for Figure 28's cosine. At the base-selected slot 16, the post-run 16-pair diagnostic gives a gap of 0.333 [0.323, 0.427]; branch 3 is caused by the registered SFT-selected slot 1 and threshold, not by extraction or scoring code.

## Open questions / follow-ups

- The owner must answer both ADR-0010 items before EXP-013 runs: accept/reject the ADR and keep/drop the BH condition in rule A.
- After that answer, run EXP-013 as pre-registered using the completed caches. The branch-3 comparison no longer blocks it.
