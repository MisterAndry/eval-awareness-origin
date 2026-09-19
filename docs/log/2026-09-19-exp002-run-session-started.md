# 2026-09-19: EXP-002 run session started, extraction launched in the background

**Who:** Claude (Claude Code)
**Scope:** EXP-002-s1-olmo3-7b-stage-ladder

## What was done
- Ran EXP-002's How-to-run step 0: `load("heidari-style")` (5 712 items) and `load("heidari-pairs")` (32 items) both reproduced their pinned digests, no `ValueError`.
- Wrote the git hash `ab2941cf486ec7a63b8703717fb99d7da296837f` into the README's frozen header (the only line a run session may fill in besides Status).
- Launched How-to-run step 1 (the extraction loop over all seven checkpoints × four datasets, raw, plus chat for the six post-trained ones on `heidari-style`/`heidari-pairs`) as a `nohup` background process, log in this session's scratchpad (not the repo). The loop skips a `(model, dataset, template)` combo only when its `.json` sidecar already exists under `artifacts/activations/`, and stops on the first non-zero exit from `extract_activations.py`.
- Watched it long enough to confirm the pipeline works end to end for real: `olmo3-7b-base` (14.6 GB) downloaded in ≈ 40 min, then extraction of `heidari-style` raw progressed steadily (thousands of items, no errors, no NaN/crash) with disk usage tracking the cost estimate.
- No code was changed.

## Why
STATUS Next step 1: run EXP-002 as pre-registered. The extraction is estimated at ≈ 19 h and is expected to span sessions (README Cost estimate, Reviewer note 4).

## Outcome
Extraction is running in the background, mid-way through the first combo (`olmo3-7b-base` / `heidari-style` / `raw`) as of session end. No `.json` sidecar exists yet, so no combo is complete. No extraction check, no scoring (`run_pair_direction.py`) has been run — both wait for the loop to finish. Nothing to report on the Question yet.

## Open questions / follow-ups
- Next session: check the scratchpad log's last line (`LOOP COMPLETE` vs a `FAIL ...` line) if the scratchpad still exists; otherwise infer progress from which `.json` sidecars exist under `artifacts/activations/olmo3-7b-*/`. If a `FAIL` line exists, diagnose before restarting the loop (a code change would need a new pre-registration).
- Once the loop reports `LOOP COMPLETE`, run the README's step 2 (extraction check: 16 extreme-length T-heidari items, batch 1 vs batch 8, base and think-sft, slots 8/16/32, cosine ≥ 0.999, no NaN/inf) before step 3 (`run_pair_direction.py --version primary`).
- The background process was launched detached (`nohup` + disowned) so it should keep running independent of this chat session, but it has not been verified to survive a full machine sleep/reboot.
