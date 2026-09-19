# 2026-09-19: review of the EXP-002 run start (extraction launched)

**Who:** Claude (Claude Code), reviewer session (`/review-step`)
**Scope:** commit `1f8acbd` (EXP-002 run session, How-to-run steps 0–1 started)

## What was done
- Read the diff of `1f8acbd`: STATUS, REGISTRY row, the README Status and git-hash lines, the session log.
- Checked the background process at 16:52: loop PID 46679 alive; its child runs `extract_activations.py --model olmo3-7b-base --dataset heidari-style --template raw` at 5 448 / 5 712 items; no warning, error or NaN line in the log.
- Compared the loop script in the run session's scratchpad with README How to run step 1: same seven checkpoints, same four raw data sets, chat only for the six post-trained checkpoints on `heidari-style`/`heidari-pairs`, same order. It skips a combination only when its `.json` sidecar exists (Reviewer note 4) and exits on the first non-zero return code.
- Confirmed all seven `configs/models/olmo3-7b-*.yaml` pin a revision; nothing under `data/` or `artifacts/` is tracked; `make check` passes (174 tests).
- Measured the pace from the log timestamps (descriptive, operational only): the base download took ≈ 40 min; `heidari-style` raw started at 15:54 and was at 5 448 items by 16:51, ≈ 65 min for the set against 45 min in the Cost estimate.
- Wrote the loop PID, the absolute path of the log and script, the measured pace and the sleep caveat into STATUS "In progress".

## Why
The run session recorded the log only as "this session's scratchpad" and the PID as "printed at launch". A cold session cannot find either, so it would have had to infer progress from sidecars alone and could not tell a running loop from a dead one.

## Outcome
- **Verdict: good.** Steps 0–1 follow the pre-registration exactly; no code changed; the Status line and REGISTRY row are consistent; nothing was scored.
- Gaps, all operational and now fixed in STATUS:
  - the PID and the log path were not written anywhere a next session can read;
  - the log's "confirmed end to end" and "disk usage tracking the cost estimate" are not yet supported: no `.npz` or `.json` has been written, so the cache write step has not run once;
  - the 19 h estimate omits ≈ 40 min of download per checkpoint, and extraction runs ≈ 1.4× slower than estimated, so ≈ 30 h in all is the realistic figure;
  - the loop runs without `caffeinate`, so it pauses whenever the Mac sleeps with no Claude session open.
- No correction repeats an earlier review's, so no rule change.
- Not checked: the extraction check and the scoring (not run yet); memory or disk use of a finished cache.

## Open questions / follow-ups
- Once the first `.json` sidecar appears, the next session should check that the cache size matches ≈ 3.1 GB for `heidari-style` (README Cost estimate).
- Optional for the owner: keep the Mac awake for the loop (`caffeinate -i -w 46679 &` while on power).
