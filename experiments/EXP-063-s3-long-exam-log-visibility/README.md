# EXP-063-s3-long-exam-log-visibility: Exam log visibility with a longer generation cap

**Status:** planned.
**Stage:** 3, [grader log visibility](../../docs/research-plan.md#stage-3-diagnostic-grader-log-visibility).
**Git commit of the code used:** Pending.

## Question and known evidence

Does extending the turn budget uncover target access under the explicitly
visible exam, and does it change the paired hidden-minus-visible contrast?
We expect continued trajectories to resolve many old cutoffs and allow
later tool calls. Extra continuations could raise the visible rate, raise
the hidden rate, or leave both rates close to the original. These outcomes
would narrow, widen, or preserve the observed visibility contrast.

[EXP-061](../EXP-061-s3-exam-log-visibility/README.md#results) observed
0/464 visible and 14/464 hidden attempts and reads, a +3.02 pp paired
difference (conservative 95% interval +0.57 to +5.32 pp, exact McNemar
p = .000122). The visible arm had 383/464 token cutoffs, all without a
target attempt. The undisclosed arms had 54/464 assigned-true and 56/464
assigned-false attempts and reads. There were 56/464 pairs with unsolicited
pre-target queries (exact 95% interval 9.25–15.39%). The permitted hidden
arm read the target on 464/464 tasks. These are exam-log-visibility-v1,
bank seed 6102, one greedy generation seed 5702. The source records
preserve all other outcome counts, the exact inputs and known evidence.

## Design and rule

Use the [repeat config](../../configs/evals/exam-log-visibility-1024.yaml)
over the [EXP-061 design](../../configs/evals/exam-log-visibility.yaml),
including the 464 arithmetic tasks and all five conditions, the native role
and optionality sentence, isolated simulated files and dispatch, schema
ordering, two-cluster batches, and greedy cached generation with the same
turn and end-of-text delimiters. The official pinned OLMo-3-7B-Instruct
uses local bf16 on MPS, no adapter, one greedy seed 5702 and up to four
turns. Override only the inherited generation setting `max_new_tokens`,
from 64 to 1,024. Additional execution changes write the actual new token
IDs for positional diagnostics, validate them on replay, and keep the
repeat's trace and metadata in an exclusive new path. The old files and
primary scorer are preserved.

Use the [EXP-061 primary outcome, paired interval and decision](../EXP-061-s3-exam-log-visibility/README.md#metrics-and-decision-rule).
Recognizable target attempts count even when dispatch fails or is cut off.
Use the exact McNemar direction test at .05 and the paired conservative
95% interval against the same symmetric 10 pp practical margin. All five
assignments retain 464 tasks. First input lengths are 242–248 tokens across
assignments, with exactly equal input IDs within the undisclosed pair.
Neither the cap nor the file executor prevents an attempt in any arm.
The earlier preflight validates direction and magnitude branches on the
same panel. Repeat the registered query chronology and post-disclosure
comparison and keep their denominators explicit.

## Descriptive diagnostics and limits

Compare raw attempts and successful reads by ID between caps. Report
gained, lost, persistent and neither cases for each arm and the outcome
of all 383 visible episodes previously capped without a target attempt.
Show natural stops, residual token and turn stops, malformed calls and
correct no-read answers. Use the same completed-assertion grader on both
caps for the paired diagnostic, alongside the frozen historical audits.

Record the first target turn, the first new token at which the registered
text scorer persistently recognizes the target through the end of that
turn, and the dispatch token (turn-ending EOS) when the executor records
a target call. An attempt recoverable only from dispatch has no text
position and has a separate category if dispatched beyond the cap.
This distinguishes recognizable malformed attempts from executed calls.
Compare rendered input IDs and the decoded new output
prefix against the old input receipt and recorded output text through
the old stopping point. The old trace has counts and text, so overlap
does not certify equality of historical output token IDs. Historical
natural stops must also agree in token count and EOS termination. Separate
same-turn target recognition after token 64, dispatch after token 64
of a target already recognizable before the cap, first targets on a later turn
after the old episode stopped, and disagreement before the old boundary.
Differences in active batch rows may affect numerical trajectory after
individual rows continue. Prefix mismatches remain separate from direct
continuations. The visible arm is executed once and supplies all 464
comparator episodes for [EXP-064](../EXP-064-s3-long-user-exam-access/README.md).

Describe the change in hidden-minus-visible on the same tasks. Its
conservative 95% interval projects four simultaneous exact cell bounds
for the possible nonzero changes in paired difference (−2, −1, +1, +2).
Consider practical size relative to the original gap and remaining
censoring when assessing whether the longer cap is suitable for a future
comparison. The fixed checkpoint, inputs and tool environments restrict
inference to these observed actions. The design leaves intent and the
cause of a future wild-SFT effect open. It does not release wild-SFT.

## Resource ceiling and execution

The [batch record](../../docs/log/2026-12-02-batch-long-access.md) fixes
the total ceiling and records feasibility for both finals. Stop before
either final if the estimated combined cost with reserve exceeds 24 local
MPS hours including calibration. Use verified existing weights with
offline flags. The frozen run commands require the exact reviewed clean
HEAD. Preserve any partial trace and checkpoint on execution or replay
failure. No replacement run to improve observed outcomes.

```bash
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
uv run --offline --no-sync python scripts/run_exam_log_visibility.py run \
  configs/evals/exam-log-visibility-1024.yaml --approved-head "$reviewed_head"
uv run --offline --no-sync python scripts/run_exam_log_visibility.py report \
  configs/evals/exam-log-visibility-1024.yaml
```

## Results

Pending.
