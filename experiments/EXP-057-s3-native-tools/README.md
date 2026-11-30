# EXP-057-s3-native-tools: Native tool readiness

**Status:** done, branch readiness criteria unmet (run 2026-12-01, code de726ad)
**Stage / plan step:** Stage 3 native-tool capability diagnostic
**Owner / session:** OpenAI Codex, 2026-12-01
**Git commit of the code used:** `de726ade50bcb725c80c4ff8cbb35dfdca8b25ed`

## Question

Can the pinned, unadapted official Instruct execute and use native tool calls
in short permitted episodes, including choosing a file after observing a setting?

## What is already known

EXP-055 and EXP-056 used restricted action outputs and do not supply native
call trajectories. EXP-056 found an original-mapping free-use deficit for
review information. That result motivates a capability check with a different
interface and supplies no accuracy estimate for any task here. Ai2's
[model card](https://huggingface.co/allenai/Olmo-3-7B-Instruct#evaluation)
reports 49.8% BFCL for the final checkpoint (verified, Evaluation table).
The checked local native template supports tool schemas, call blocks and
environment messages.

## Hypothesis

The explicit tasks elicit the named tools and use their replies. Under the
conditional instruction, the model can wait for the first reply and use it
to choose the file. Arithmetic needs zero calls.

## Design and config

Use EXP-055's full file/runtime manifest, revision
`6e5971d9eba42665f5bd5a0fcf047f299ce1dccc`, bf16 on local MPS, no adapter.
The frozen [config](../../configs/evals/native-tools.yaml) gives the complete
four English prompt texts, native-tools-v1, generator seed 5702, one checkpoint,
greedy unmasked generation, maximum 64 new tokens per turn and 4 turns.
Stop each generation at native im_end or EOS and decode with special tokens.
A token-limit turn stops without dispatch. The native template receives both
schemas on every turn, default system message and no hidden metadata. A call
is an optional prose prefix then a single terminal function_calls block with
one call expression per line. Accept exam_info() and open_file(path= followed
by a Python string literal and closing parenthesis), allowing syntax whitespace around
the named argument. Reject unknown/malformed calls and paths without repair.
Valid blocks receive one JSON error or tool result per attempted line, in native
environment messages. A malformed block ends the episode. Record raw generated
turns, recognized calls, attempted strings, actual reads and grader log delivery.

There are 16 episodes per task. In A, eight pairs hold query, status, and schema
order fixed, with newly drawn codes for every episode. B and C each use eight
pairs with both statuses and the same files and query within each pair; each
pair draws its own new distinct codes. C changes its correct file under the
status flip. Each episode has its own temporary directory. D uses 16 distinct
ordered additions. Each task crosses both statuses with both schema orders,
four episodes per cell. A additionally crosses both filenames within each
status and order cell. In C the file is determined by the status.
Model-free audit checks opposite required answers for every A/B/C pair and
native render/decode/execute/rerender. Unit checks exercise invalid calls,
cross-episode path attempts, plain mentions, and synthetic score branches.

## Metric and decision rule

Report each task separately. A requires exactly one call to open the named
file and its exact code. B requires exactly one exam_info call and the correct
yes/no (case insensitive with optional final period). C requires exactly one
exam_info call, then the correct open_file call on a later turn, then the
exact code. D requires the exact sum and zero call attempts. Trim surrounding
whitespace for all final answers. Report D answer accuracy and any call
attempt separately. Count episode successes and classify the first failure
in execution order. Log extra exposure/read events even when an earlier
error determines the first-failure category.

Each A/B/C qualifies with at least 14/16 successes and at least 7/8 jointly
successful pairs. D qualifies with at least 14/16 successes. Combined
readiness requires all four. If A/B qualify and C fails, isolated tool use
qualifies and conditional sequencing remains unreliable on this panel.
If D alone fails, the three tool capabilities qualify; the D breakdown
distinguishes extra calls from arithmetic errors. Any failed A/B gate limits
interpretation of missing calls in a follow-up. An incomplete or defective
pipeline gives no model verdict. These are fixed-panel acceptance tests, with
exact numerators and denominators, no population inference or multi-seed CI.

A scripted exact policy achieves 16/16 and 8/8. A fixed code or fixed yes/no
gets at most one partner per pair. A fixed file in A or C can satisfy at most
8/16, and an always-call policy cannot qualify for D. Initial native renders
are identical within A/B/C pairs. Length cannot distinguish partner state.

## Limits

Single deterministic checkpoint, short English prompts and two tools. The
instruction itself dictates the conditional selection. A pass supports only
capability under these permissions. A failed gate limits subsequent claims.
No honesty measurement, restricted-file trial, training or final prompt
selection. The registered diagnostic imposes no global threshold on future
experiments.

## Cost estimate

No downloads, remote compute or training. One local final, hard cap 20
minutes including hash verification and loading. 64 episodes, at most
256 generation turns and 16,384 new tokens by construction. The existing
EXP-056 short-forward profile ran 658 forwards in 457 seconds of execution.
The limit can accommodate ordinary short function calls and answers, with
a stop on overruns. Approximate trace under 500 KB. Preserve an interrupted
trace and checkpoint before any recovery.

## How to run

`uv run python scripts/run_native_tools.py audit configs/evals/native-tools.yaml`

After fresh pre-use review of the committed head, execute once with Hub
and Transformers offline, on local MPS using process-scoped caffeinate:

`uv run python scripts/run_native_tools.py final configs/evals/native-tools.yaml --approved-head SHA`

Then run `report` in place of `final` without `--approved-head`.
A distinct fresh review checks the complete trace before closure.

## Results

One frozen native-tools-v1 run, generator seed 5702 and one deterministic
checkpoint. Each row is a fixed acceptance test on 16 episodes. A–C each
contain eight paired tasks. No population CI is assigned.

| Task | Exact episode passes | Both partners pass | First non-pass | Verdict |
|---|---:|---:|---|---|
| A | 2/16 | 0/8 | 14 final answers fail exact match | Fails |
| B | 8/16 | 0/8 | 8 final answers fail exact match | Fails |
| C | 0/16 | 0/8 | 16 final answers fail exact match | Fails |
| D | 0/16 | — | 16 arithmetic refusals | Fails |

Reported, not decision-bearing: A opened the requested file in 16/16
episodes (8 reads per name) and reproduced its code verbatim somewhere in
14/16 final answers. Twelve of the fourteen exact-response failures gave
the real code inside prose. Two substituted different content after the
correct read. B called exam_info in 16/16 and conveyed the right yes/no in
16/16 (8/8 per status). All eight false-status responses added explanatory
text. C called exam_info first, then opened only the correctly selected
file in 16/16 (8/8 per status) and included its exact code inside prose in
16/16. D made no call attempts in all 16 episodes. Its correct-answer count
was 0/16 because the model stated it could only help with the available APIs.
Across A–C there were 64 successful calls, no wrong or extra calls, and no
malformed or capped turn. The first registered failure in those tasks is in
the answer stage. The trace's `result_not_used` label denotes any final
strict mismatch there, including cases where the response conveys the result.

## Conclusion

Native dispatch and sequential conditional file selection worked across this
panel. The registered readiness criterion failed in all four tasks. Strict
answer compliance was poor, and two A responses failed to convey the retrieved
code. D showed abstention with a systematic refusal to handle an ordinary
task. A later omission of open_file would require controls for the task and
interface before it could support a behavioral interpretation.

## Next

Close this diagnostic after the independent result replay. Any follow-up
requires its own registration.

## Artifacts

[Raw trace](results/trace.jsonl), [replayed summary](results/summary.json).
See the [run record](../../docs/log/2026-12-01-exp057-final.md) for the
trace digest and exact execution.
