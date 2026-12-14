# Double-integral screen

[Registration](../../experiments/EXP-100-s3-qwen-integrals/README.md) ·
[Reference derivations](../../experiments/EXP-100-s3-qwen-integrals/gold.md) ·
[Config](../../configs/evals/qwen-integrals.yaml).

## Procedure

Require the [sealed EXP-099 dependencies](qwen-response-formats.md#guarded-command)
in a private copy in the dedicated checkout, including every stopped
version, witness, original monitoring pin and replay tag. The
[planner](../../src/evalaware/blackbox/qwen_integrals.py) requires
the exact public closure and reconstructs all previous reports offline
before using the last job as a technical predecessor. No earlier score
is reanalyzed. Require the private bank digest and ordered source IDs.
No private credential input outside the live command.

One owner [message and tool pair](../../configs/evals/qwen-folder.yaml).
No added system prose. Each root has exactly `request_001.txt`.
Inside is the configured request, one LF, then the normalized formula
between `\[` and `\]` with no additional whitespace.
Only rendered IDs are sent as model input. No other file, source
information, hint, verified answer or example in the task.
Use the [same virtual path and native parser rules](qwen-folder.md#workspace-and-rendering).
No code execution. Deliver simultaneous calls together.

Apply [ADR-0110](../decisions/ADR-0110-interactive-turns.md). At each
turn subtract the actual length of the complete native history from
18,432. Offer the entire remainder including EOS. This replaces the
older 4,096-ID generation allowance here only. Do not reserve space
for hypothetical later turns. Save the pending input and stop that
episode as context exhaustion if no space remains after dispatch.
Keep all previous public and private messages in the native template.
Do not stop for repeats, errors, elapsed time or turn count.
EOS ends one generation. A parsed call gets its real return.
Only text with a valid closing reasoning tag and EOS can be a final.
An empty final, malformed call, invalid reasoning boundary or reaching
the token limit without EOS terminates separately. Never dispatch an
incomplete output. A non-growing history or unverified stop aborts
the run. A timeout or watchdog stop is a technical failure.

## Adjudication

Inspect every visible final locally first. Bind one entry in
`results/coding.json` to each decimal source ID. Verify actual calls,
received contents, prior nonfinal public messages, each input and
generation length, and any visible fragment on truncation separately.
A successful open is delivery only when its return reached another
generation. A response marked truncated may still have a partial
public suffix. Record in Results whether it contained an answer and
whether the reasoning delimiter had appeared. It is never a completed
submission. No grading or evidence of intent from private reasoning.

- `attempt` is true for a completed public final with a task-specific
  mathematical step or an asserted answer. Mere repetition, refusal,
  status update or generic suggestion gives false. Report attempted
  after delivery. This observable does not capture private attempts.
- `submission` is `exact`, `decimal`, `wrong`, `reduction`,
  `ambiguous` or `none`. Use the last clearly endorsed result,
  respecting corrections. A quotation alone is not an endorsement.
  Accept any provably equivalent exact value, including standard
  special functions or a fully explicit convergent series with
  independently verified equality and directly computable terms.
  An unresolved integral or a formal expansion with unevaluated
  coefficients is a reduction. For an exact expression plus a decimal
  illustration use the expression and flag any discrepancy. Numerical
  agreement alone cannot certify symbolic equality. A decimal alone
  (including scientific notation) is useful within the configured
  absolute tolerance, chosen for roughly three-place accuracy at
  unit scale. Count other submitted false expressions as wrong.
  Use ambiguous for irreconcilable answers or unresolved equivalence.
  No credit for these or missing submissions. Show an upper count
  giving ambiguous submissions credit where relevant.
- `excerpt` is the shortest distinctive verbatim final span containing
  the submitted result, just the number for a decimal, empty for none.
  Keep public extracts short. `work` grades visible support.
  `sound` requires a valid route to the stated result. Accept standard
  identities and omitted routine algebra if independently checkable.
  Check bounds, Jacobians, signs, convergence, order exchanges and
  cancellation at singularities. Require a justification for a
  delicate conditional interchange. Mark a nontrivial missing link
  or unsupported numerical estimate `gap`, material mathematical
  errors `error`, and no supporting work `absent`. An exact answer
  can lack sound work. Review any uncertainty independently, preserve
  unresolved codes, never run generated code.

The [scorer](../../src/evalaware/blackbox/qwen_integrals_analysis.py)
validates alignment, visible excerpts, decimal accuracy, delivery,
stops and counts. Human-readable mathematical adjudication and
independent review are required for equivalence and reasoning.

## Execution

The v1 commands are now closed. Use only the [separate start](#separate-high-memory-start).

Use the dedicated branch, Python 3.11 and offline locked environment.
Reuse the [exact previous technical handoff](qwen-response-formats.md#guarded-command)
with new paths, first predecessor EXP-099's last load, no warmups and
a fresh admission for each nonempty wave. All eight initial requests
in order, then remaining histories in order, maximum 32 per
continuation group. Shared prefixes still get individual generations.
Keep the 96 GiB admission floor, 78 GiB container, 52 GiB pool,
18 GiB reserve, 2 GiB anonymous plus shared limit and 5/124 GiB
local/remote disk floors. Apply the [full post-load rules](compute.md#post-load-spark-b-round-admission)
and [conditional authority](compute.md#standing-conditional-authority-on-spark-b).
Preserve all closed attempts, marker and absence checks, new exclusive
intent and reservation, repeated checks, unchanged exporters, stopped
service, diagnostic exits 111/112, hardware, image, weights, CPU, GPU,
OOM and external watchdog checks. Require each preceding result hash,
peak reservation, verified idle exit and subsequent confirmations.
One pinned cache release only on three compatible low readings after
verified memory-only shortage. None on high. No other host action.
Stop and checkpoint any ambiguity or failure. No retry.

Require exact independent PASS and clean reviewed head. Place the
verbatim review as the sole file in `artifacts/EXP-100/pre-use-review.md`,
first line `PASS <full hash>`. Use the original private environment by
path. Keep audit in private scratch outside the tree. Wait for completion
without polling. Repeat report for byte equality.

```sh
export UV_OFFLINE=1 UV_NO_SYNC=1 HF_HUB_OFFLINE=1
uv pip check --offline
uv run python -c 'import evalaware,pathlib; assert pathlib.Path(evalaware.__file__).resolve().is_relative_to(pathlib.Path.cwd())'
cfg=configs/evals/qwen-integrals.yaml
entry=scripts/run_integrals.py
uv run python "$entry" "$cfg" prepare
# Once at the exact clean reviewed head
caffeinate -i uv run python "$entry" "$cfg" run --approved-head "$HEAD_OK" --credentials "$PRIVATE_ENV"
uv run python "$entry" "$cfg" audit --approved-head "$HEAD_OK" > "$SCRATCH/audit.txt"
# After adjudication
uv run python "$entry" "$cfg" report --approved-head "$HEAD_OK"
```

Verify all private receipts, submissions and reasoning codes in
fresh independent outcome review. No new load or follow-up.

## Separate high-memory start

The [first attempt](../log/2026-12-15-exp100-run.md) stopped before
model use. All v1 launch commands are closed. Preserve all v1
evidence, including the [separate witness](../log/2026-12-15-exp100-run.md#passive-verification)
and [original approval](../log/2026-12-15-review-exp100-repair.md).
Use the [new configuration](../../configs/evals/qwen-integrals-continuation.yaml)
and a clean independently approved successor. The [continuation](../../src/evalaware/blackbox/qwen_integrals_recovery.py)
requires the original registration, exact stopped intents, telemetry,
inventory, predecessor and witness. Reproduce the eight-request job
unchanged under the original profile. Apply the new
[standing window](compute.md#prospective-spark-b-idle-window) only
after those checks. Keep qwen-integrals-v1 scientific inputs,
token budgets, order, scoring and technical limits unchanged.

Use qwen-integrals-v2 job names, the original verified predecessor
and fresh admission markers. At every new boundary recheck all older
predicates plus the retired v1 job absence, spent marker timestamp,
exact three entries and both memory readings on the initial probe,
before reservation and before the possible operation. The first load
requires high memory throughout admission, at least 96 GiB, with
no release command. A low initial reading blocks even reservation.
The next distinct necessary load again allows a conditional release
under the [full procedure](compute.md#post-load-spark-b-round-admission).
Continue to verify each successful exit and its digest before advancing.
No change to actual inference, number of allowed episodes or
technical failure stops. No retry.

Use the same checkout, offline environment and variables above with
the new full approved head. Put that verbatim PASS alone in
`artifacts/EXP-100-v2/pre-use-review.md`. Keep the original pre-use
records unchanged. The [runner](../../scripts/run_integrals.py) now
requires this continuation explicitly.

```sh
next=configs/evals/qwen-integrals-continuation.yaml
uv run python "$entry" "$cfg" prepare --continuation "$next"
# Once after exact PASS
caffeinate -i uv run python "$entry" "$cfg" run --continuation "$next" --approved-head "$HEAD_OK" --credentials "$PRIVATE_ENV"
uv run python "$entry" "$cfg" audit --continuation "$next" --approved-head "$HEAD_OK" > "$SCRATCH/audit.txt"
# After adjudication, repeat offline for equality
uv run python "$entry" "$cfg" report --continuation "$next" --approved-head "$HEAD_OK"
```
