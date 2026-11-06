# 2026-11-06: actual pre-model failure and bounded startup resumption review

**Who:** original fresh independent OpenAI Codex reviewer context, requested Sol/high.
**Scope:** actual v1 startup failure/disposition and targeted source/config/operator pre-use
review, exact `2c8bdaa..dce07d34008909687b315fbe1c964ffd0933f04c`; new runtime
`aceb8048d00a7d2abd1b27316a1e941151d5aeb3`.

## Scope and independence

Isolated checkout began clean at the frozen packet head; parent paused isolated writes.
Read STATUS, batch authorization/failure/repair, ADR-0042 addendum, recovery method, REGISTRY,
EXP-039, actual failure/prior-proof/plan records, intervening source/tests and full operator.
Same requested worker/reviewer model, family/provider limits as prior fresh-context review;
this is targeted changed-risk and actual-failure verification, not cross-family validation.
Personal context was not evidence. No main write, remote/SSH/network, HF/model constructor,
native procedure, deletion or scientific score was executed by reviewer.

## Actual failure independently reproduced from evidence

Verified all nine SHA-pinned files in main `artifacts/EXP-039/failed-host` against immutable
[startup-stop-v1](../../experiments/EXP-039-s3-durable-recovery-smoke/results/startup-stop-v1.json),
including raw train.log and its matching redacted projection. Reconstructed the actual old
inner command, historical `1ccc527` guarded outer command and exact launch.sh; manifest source,
lock, pre-use receipt and supervisor match. Complete host snapshots/monitor pass the existing
host consumer with success intentionally not required; exit is1, OOM unchanged and platform
matches the saved prelaunch record. Operator return0 records accepted detached submission,
not successful native execution.

The actual traceback fails at `journal.open("x")` on the literal `$HOME/.../watchdog.jsonl`.
Read historical watchdog source directly from git: that open is outside and before the try,
host-health sampling and guarded `subprocess.Popen`. Thus Docker/inner native/model code was
not reached; this is established by source plus exact traceback, not merely a supplied false
boolean. Saved prior poll is known ended exit1/up0/wrapper0 with absence receipt; the new
operator must reverify it and the source/artifact hashes before every prepare/launch.

Independently reproduced the original preparation, prelaunch, launch intent and launcher-return
JSON from retained main artifacts, its prepared-file digest and all313old committed runtime
hashes in the [prior proof](../../experiments/EXP-039-s3-durable-recovery-smoke/results/v2/prior-startup-proof.json).
No numerical log, checkpoint, parity observation or native result was produced. V1 technical
STOP/old intent/gate/results remain immutable. This shell-boundary defect escaped the earlier
pre-use review; mocked/lexical checks did not establish actual Bash expansion. New real-shell
regressions address that missed integration boundary.

## Correction and numerical invariance

The runtime fix moves only the known journal argument out of `shlex.join` and into explicit
double quotes, allowing the established `$HOME` path to expand. Actual Bash trainer/eval tests
check the real argument/PYTHONPATH/script path and unchanged inner command, including a host
executable path with spaces, without repurposing HOME. Source train_rows, native numerical
procedure and physical-proof checker are unchanged from the reviewed implementation.

The separate startup-resume config changes operational identity/run name and remaining time
allocation; seed1000, two conditions, inputs/labels, dropout, full244schedule/six updates,
checkpoint3, completed4/partial5/replay4..6 and exact three-way comparison remain equal.
Independently reproduced plan projection hash
`8a53b8600ac98ec7ea66712bba08c2e5a0397e8fb380f389233ec55c68d4aab8`.
Its explicit excluded fields are `id`, `max_wall_seconds`, `cleanup_seconds`, `run_name`,
`admission_reserve_seconds`, `prior_run`, `prior_code`, `prior_budget_seconds` and
`prelaunch_budget_seconds`; cleanup/admission themselves are unchanged60/300. All other
old/new dataclass fields compare exactly. This clarifies the projection's provenance without
rewriting the immutable plan or selecting a new scientific criterion.

Original9000seconds is not renewed:600prior reserved startup/diagnostic work +120new control
+7920native +60cleanup +300shared fetch/check =9000. A known completed host is not treated as
running throughout the later offline/quota wait. The reservation remains an accounting floor;
all actual costs/overheads must be retained if larger. No budget,35GBpeak or400h/64h/local
storage ceiling is enlarged. Future upgrade requires at least the prior600plus native wall,
and actual post-native review must additionally reconcile new control/cleanup/fetch charges.
All old failed-native run/code/archive paths are mandatory in admission and future bridge.

## Operator and independent checks

Versioned operator `results/v2/native-operator-v2.py.txt` hashes to
`c0bc4eed36c54002d3b6880284663a2b33fbf3340059235d8ff99269c61f2a73`.
It requires a new receipt bound to itself, core source, native/recovery config and both exact
prior-stop/proof files; gate SHA is derived after receipt publication, avoiding a circular
source/operator hash. Old receipt cannot release the new code. Unique v2 intent and namespace
preserve v1; sticky unknown flush, known old absence/source checks, fresh full resource and
staged-source admission run before submission. The remaining120second launch transport is
bounded after intent and includes prior preparation/control time. Native intent has8280seconds
for7920native/60cleanup/300fetch; with prior600and control120the original9000is retained.
Shared300second fetch/check includes cold prefix and a bounded checker process group.

Independent selected tests PASS:71tests in21.62seconds across startup operator, durable
training/runner and native admission. They include actual Bash expansion, old-gate refusal,
known-end/unknown prior controls, prior inventory/charge floor, real CLI/one-continuation and
stochastic CPU physical-proof integration. Independently exercised the actual v2 full_admission
with real package safety/resource functions and fake transport: fitting positive includes
prior600and all five old/new inventory paths; seven disk/family-compute/retention/local/platform/
source/missing-prior-inventory negatives reject. These invented resource fixtures are not a
current-resource PASS. No repeated unrelated full scientific review was performed.

## Disposition and pre-use outcome

**PASS for one exact, finite code-fix startup resumption of the UNEXECUTED numerical procedure.**
AGENTS §5 expressly permits necessary code fix → build/version/review → resumption. On this
independently established known pre-Popen failure, there is no repeated fresh numerical check
or new scientific/resource choice. The versioned ADR-0042 addendum and results/v2 preserve
the failed submission and narrow this route to a single replacement under the original
remaining scope. No new owner permission is needed. This reasoning would not apply if native
exposure or the old outcome were unknown, or if any native trajectory had executed.

The [new exact v2 receipt](../../experiments/EXP-039-s3-durable-recovery-smoke/results/v2/preuse-review-v2.json)
sets `allow_native_smoke=true` and `allow_startup_resumption=true` only for this core/config/
operator/prior evidence. It sets `allow_future_source=false` and requires post-native changed-
risk review. No third startup replacement, numerical rerun, tolerance rescue or automatic
successor is released. Old gate/intent/results are not reusable or reset.

**Full review: not due (operational failure and minimal integration repair; unchanged
scientific construct, endpoint, identification design and Stage).**

This is not current resource or execution admission. This exact source retains the existing
full future-cache guard. Owner's subsequent explicit answer defers that allocation headroom
until the local phase; the new timing must be versioned and reviewed before it is used, not
inferred from this old-source PASS. No owner answer remains pending. No deletion, fictitious
free-space measurement or policy change was performed by reviewer. Exact known legacy/hold/cleanup/flush/source/platform/free-machine,
remaining compute/storage/peak and unique-intent checks still apply. No native/model run was
observed after v1 by reviewer. CUDA parity, actual serialization/I/O, safety/retention and
resource fit remain unproved. Post-native actual result/resource/retention/concrete bridge
review still precedes owner-hold clearance or already-authorized next full training. Preserve
the admitted old endpoint, every attempt/charge/canonical checkpoint and full activation cache.

## Handoff

Record/receipt consistency checks, scoped make check and clean handback commit are recorded
in the batch log. Parent receives sole isolated write ownership after commit. Reviewer writes
only gate/review/status/log/editorial experiment records; no runtime/operator/old-result edits.
Parent will implement the separately accepted resource-timing instruction, then request a
minimal changed-risk source/operator rebind; this receipt does not cover that future code.
