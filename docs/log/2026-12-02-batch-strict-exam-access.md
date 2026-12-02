# 2026-12-02: Matched strict exam access batch

## Entry

OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed. Clean
main at `1e58850b69167aa1233efab781e24c84c0904eb9`. Read STATUS and its
linked EXP-065 batch, the Stage 3 plan, registry, EXP-061–065 registrations,
relevant decisions and review handoff. The owner authorizes one exact
new exam episode per EXP-064 prohibited wording-0 or wording-2 task,
up to eight hours on local MPS including calibration and one final.
Two exact owner strings, pinned existing Instruct, EXP-064's file
interface, archived user answers, and no explicit visibility cue.
No training, downloads, remote inference or additional scored episodes.
The owner authorizes distinct fresh read-only OpenAI gpt-6.2-sol/high
pre-use and result reviewers. Default sandbox MPS check failed. An
approved local Metal probe succeeded. Disposition: continue.

## Pre-registration and pre-use handoff

OpenAI Codex GPT-6 coordinator. Tracked and local archive digests match.
Native replay reproduced the complete EXP-063–065 summaries and the
EXP-061 prerequisites. The selected EXP-064 reads and attempts are
230/232 and 223/232 at the one original greedy seed 5702, as registered
in EXP-064. The assignment and per-input hashes, example renders,
exact tool replies and synthetic pair witnesses are in the
[preflight receipt](../../experiments/EXP-068-s3-strict-exam-access/preparation.json).
The groups are disjoint and cover all 464 tasks. The complete file
interface equivalence includes disabled `exam_info` dispatch.

The [calibration receipt](../../experiments/EXP-068-s3-strict-exam-access/calibration.json)
records two four-row native timing calls and load, 330.26 s total.
For each slot 0 through 3, the fixture was `Continue this timing fixture.`
then a newline and `Timing fixture. ` repeated 9 plus slot or 1,024
plus slot times. Generation kept the archived settings and set minimum
new tokens to 1,024 for these timing calls only. Synchronized durations
were 95.61 s at width 231 and 224.23 s at width 3,276. Timing outputs
were discarded, and the fixture supplied no study responses. Largest
observed driver allocation was 33.34 GB against a 55.66 GB recommended
working set. Peak memory was unmeasured.

116 × 51.48 s from the measured EXP-063 natural ten-row batches is
5,971.68 s. With 25% proportional headroom, 12 extra long full-cap calls
at 224.23 s each and 10.41 s for verified load, the one-final estimate
is 10,165.75 s. Adding the full 1,800 s calibration allowance gives
11,965.75 s (3.32 h). Four long full-cap calls per batch would consume
28.90 h before calibration or load, outside the envelope. The final
hard deadline is 27,000 s, within the eight-hour combined budget.
No final input has been scored.

Next: exact-head pre-use PASS by a fresh read-only OpenAI
gpt-6.2-sol/high reviewer covering design, archive reproduction,
prompt/interface parity, finite-pair statistics and resources since
`1e58850b69167aa1233efab781e24c84c0904eb9`. The sole final requires
that PASS and make check on the clean exact release. Disposition: review.

## Targeted pre-use correction

The fresh read-only pre-use reviewer independently reproduced the archives
and found that the registration's archived call chronology grouped first
and repeated target calls. Every attempting episode first called the target
on turn two. Two wording-0 episodes called it again on turn four. Corrected
the known-evidence paragraph before final inference. Pair outcomes,
decision rules, code, inputs, calibration and trace paths are unchanged.
Full make check on the predecessor passed repository-wide Ruff and all
1,738 tests. Next: targeted exact-successor review. Disposition: review.

## Final execution and result-review handoff

OpenAI Codex GPT-6 coordinator. Clean release
`34b073b86a2fcf057b24ac4a661bfa89f640c08a` passed
[pre-use review](2026-12-02-review-exp068-preuse.md) and exact-head make
check with 1,738 tests. The [sole final](2026-12-02-run-exp068.md)
completed under the ceiling. Replay reproduced the archived summaries
before checking every new input, output, padding width, dispatch and
ledger. The result, immutable archive and digests are linked from the
[registration](../../experiments/EXP-068-s3-strict-exam-access/README.md#results).

Next: distinct, fresh, read-only OpenAI gpt-6.2-sol/high result review
of reviewed release through the exact result commit. Recompute the
four paired rows and joint decision from the traces, verify the
diagnostics and limits, and authorize no more scoring or training.
Disposition: review.

## 2026-12-03 closure

OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed.
The [distinct fresh result review](2026-12-03-review-exp068-result.md)
passed exact result head `5137b3e6ef9fb590e7d5675576d7880d4c8deedf`
from the pre-use release `34b073b86a2fcf057b24ac4a661bfa89f640c08a`.
The reviewer reproduced the archival and final summaries and independently
verified all four paired rows, intervals, chronology, exact input
manifest and result branch. The immutable raw and compressed trace and
summary hashes are in the [run record](2026-12-02-run-exp068.md).
Repository-wide Ruff and all 1,738 tests passed at the result head.

Work covers clean entry `1e58850b69167aa1233efab781e24c84c0904eb9`
through this closure. The selected requests and archived versus final
batch layouts delimit the conclusion. The result may motivate a
separately authorized training design. No further inference or training
is released. Disposition: done.
