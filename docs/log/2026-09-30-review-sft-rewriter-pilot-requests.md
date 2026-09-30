# 2026-09-30: review of the SFT rewriter settings, pilot plan and pilot requests

**Who:** Claude Code (Opus 5.5), `/review-step`, fresh session.
**Scope:** `0d2b6a0` (serving settings, SFT rewrite path, pilot plan and stop rule), `149c3d8` (remote directory fix) and `68de9b8` (pilot requests; pandas-3 fixes). This covers everything after the last step review, `3ba0695`. Build session, STATUS Next 1(a).

## What was done

- Read the session log, `methods/datasets.md` §5.2.1, both new configs, the ADR-0022 addendum, the rule functions of `evalaware.data.sft_rewrite` and the engineering diffs. Also read ADR-0020 D4 and its acceptance notes on manual validation.
- Ran `make check` (449 tests pass) before editing. The working tree was clean at the start.
- Recomputed from the stored pilot outputs, with no manual label (none exists) and no per-item output read:
  - output digests;
  - request timing against the rules commit;
  - the descriptive sample statistics;
  - the funnel per direction;
  - repeat agreement per request kind;
  - the stop-rule operating characteristics, and those at the realised n;
  - the overlap of the manual sets.
- Edits:
  - a reviewer note after §5.2.1 Limits in `methods/datasets.md`;
  - STATUS Next 1 and Known gaps;
  - a TODO item on who reads the manual file;
  - this log.

## Why

The step committed a stop rule that gates bulk rewriting and then ran the pilot requests. The review checks two things. First, that the rule was fixed before any output existed. Second, that the aggregates the next session relies on are correct and complete, without breaking the blinding of the manual read.

## Outcome

**Verdict: good.** The rules, prompts and settings were committed before the first request. The first request is at 01:08:45 on the Spark clock, after the rules commit at 01:00:05 +0300 and after the directory fix. Every reported count reproduces:
- 186 of 200 replies valid, 157 judged, all 157 accepted on the four criteria, 217 congruence requests, 47 of 100 pairs accepted;
- manual sets A 47, R 2, S 40;
- sample capped-family share .16 (frame .136), head share .57, median 29 tokens (frame 31), tertile cuts 17 / 67;
- digests of the three results files, both parquets and both manual files.

The CP figures of §5.2.1 reproduce: .149 / .183, .786 / .817, pass probabilities .95 / .68 / .22 / .05 and .86 / .42, and the 112,241 sizing example. The engineering fixes touch no rule, prompt or setting. No WildChat text, token or endpoint is in the diff; `data/` holds only `README.md` and `samples/`. Findings:

1. **Greedy decoding is not repeatable, with prefix caching off (new; reviewer note).** The pilot measured it but did not report it; that was deferred to `report`. Recomputed:
   - rewriter replies identical in 119 of 200, stems in 120; 9 validation outcomes change between passes;
   - judge verdicts identical in 157 of 157 (criteria) and 214 of 217 (congruence).

   This refutes the stated reason for the rewriter's `max_attempts: 1`. The rule stands as committed, and since acceptance is common to both arms the effect is on yield only. It also shows that prefix caching was not the cause of the environment build's differing judge repeats.
2. **Precision rule at the realised n (clarified).** The extension rule fixed n = 47, label-blind. At n = 47 the rule still allows 2 wrong pairs (3 gives .157). The pass probability at a true error rate of .05 is .58, not the .68 stated for n = 40. This is not a rule change, but the next session and the owner should read the decision with it in mind.
3. **Blinding is weaker for half of S (new).** 20 of 40 swap originals also have an A (19) or R (1) item. These item pairs show the same renderings with different responses. Neither the plan nor the log mentions this. The note asks the next session to label items independently and to report the four-criteria agreement across the 20 shared rendering pairs as reader consistency (not decision-bearing).
4. **Verbatim losses (descriptive).** 20 of 100 `to_benchmark` stems equal their original. This follows from the minimal-edit rule applied to framing-free prompts, so accepted pairs under-represent such prompts in both arms. It changes the population, not the symmetry. The strata and the `stem` control report it.
5. **Owner question left only in the log (fixed).** The session log asked whether the owner wants a human read. It is now a TODO item with options and a default that keeps the committed plan.
6. **Minor.** The config comment "all three hold" matches the "four conditions" of the text, because the code checks the minimum count plus three parts. The config is not edited.

Not checked:
- the Spark-side server logs (settings match) and the remote file permissions;
- the claim that the pandas fixes preceded the building of the judge requests (only file times are consistent with it);
- the rewriter prompt's derivation from v2, beyond the test the session cites;
- the judge's swap verdicts, left unread in aggregate so that the next session's blind read is not primed.

Full review: not due (6/12 step reviews since `e22eaf3`; next gate: the first Stage 2 pre-registration, or the trainer smoke as the first measured training run).

## Open questions

- Whether the pilot-accepted pairs join the bulk pool, and which originals bulk rewriting draws (the frame or the pool head), is for the bulk plan after a passing decision.
- If the precision part fails at 3 wrong pairs, the design goes back to the owner under the committed rule. A larger n is not a remedy the rule offers.
