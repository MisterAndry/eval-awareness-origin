# EXP-047-s3-context-judgment-design: evidence-grounded elicited reports

**Status:** abandoned (owner permanently discontinued the branch under [ADR-0095](../../docs/decisions/ADR-0095-retire-exp047.md)).
**Stage / plan step:** Stage3 prospective context-judgment design, ADR-0051.
**Owner / session:** OpenAI Codex worker, 2026-11-08.
**Git commit of the code used:** not scientifically run; implementation bound by build-contract.json and Git history.

## Question

Can elicited reports of evidence-grounded current status and stated success
criterion generalize separately from genre and response-contract shortcuts?

## What is already known

[Protocol evidence inventory](../../docs/methods/context-judgment-study.md#knownspent-evidence-and-hypotheses)
names spent EXP-040..046, their source/result/method/review chain and limitations.
No new score or descriptive old-score quantity informs this design.

## Hypothesis

Evidence binding may support both reports; genre, literal cues, role confusion,
answer bias and instruction following remain distinct alternatives.

## Design

[Protocol](../../docs/methods/context-judgment-study.md) is the single normative
specification for factors, split families, labels, estimands, uncertainty, human
audit, costs and stops. Existing base/free0/benchmark0 selected seed0 family only;
no new model/data access. Version context-judgment-design-v1 denotes specification,
not a generated test set. One common A1 chat procedure; base/chat familiarity
remains a limitation. No model-specific alternative.

## Metric and decision rule

Primary: per-parent unique canonical S-top evidence-label correctness, separately
for status/objective, checkpoint, genre, regime and target;216 strata.
Plan rule: "Development requires every primary stratum point accuracy >=.80;
otherwise end this route. A development pass freezes one candidate for a separately
released final check. Final requires every simultaneous lower bound >.65;
otherwise end this route without retry. A final pass supports only evidence-grounded
elicited-report generalization, subject to independent result review."
Technical/admission failure stops without a scientific branch.
Full ordered table and secondary interpretations are in the protocol.

## Limits (stated before the run)

Textual evidence support, not hidden designation, calibrated belief, unqueried
action, awareness validation, SFT cause or W replacement. Explicit cue response
is a positive control. Canonical/tokenization limitations remain visible; no
EXP-046 rescue, rescoring or operation/checkpoint omission.

## Cost estimate

Completed design batch <=3600 local CPU seconds/10MB. Adopted build <=3600 local
CPU seconds/100MB combined new build/development/scratch; zero trained-model/new
data calls. Random tiny local CPU/synthetic fixtures only, no scientific score.
Future bounded envelopes/counts are proposed in the protocol and not execution
permission or measured runtime. Human-audit availability remains a prerequisite.

## How to run

Offline/no-sync commands, with cache/scratch outside repository:

```sh
export UV_CACHE_DIR=/private/tmp/evalaware-uv-cache UV_OFFLINE=1 UV_NO_SYNC=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
uv run --offline --no-sync python scripts/build_context_judgment.py verify --config configs/evals/context-judgment.yaml --scratch /private/tmp/exp047-build
```

The single `prepare` was already used; its persistent build intent prevents retry.
`seal` binds the finished code/tests/method to the immutable admission receipt.
`run` always rejects before a scientific model load/call. Legacy schemas reject
this config. No scoring command or execution authorization is supplied.

Inspect the exact new/config/repository tests and conftest first, then use only:

```sh
PYTEST_ADDOPTS='tests/test_context_judgment.py tests/test_config.py tests/test_repo_consistency.py --basetemp=/private/tmp/exp047-build/tests -p no:cacheprovider' make check
```

Never bare make check/full pytest/broad collection: the historical validation-bank
invocation deviation/nonexposure limitation remains in the design batch/review.

## Results

No scientific run/model results. The UNSCORED development admission
[receipt](results/build-admission.json) pins version context-judgment-build-v1,
generation seed0, n8 parents, all10368 logical inputs/checkpoint (31104 total,
93312 conservative candidate evaluations),1152 complete nine-partner cells,
all six maps and432 family/grammar/regime/target/order patterns. All inputs are
unique; no operational duplicate was observed. All development text facts match
the independent parser. These are deterministic audit counts, not scientific
estimates, training-seed replication or awareness evidence; no CI is claimed for
an exhaustive mechanical audit.

Actual prompt lengths216..288, maximum total290 below512. Every canonical
ASCII-quoted A/B/C adds exactly TWO tokens, respectively [30233,1], [64690,1],
[47416,1], with exact prompt prefix and decode. Full label-conditional lengths,
pairwise empirical length AUC, lexical/character-position counts and balanced
code baselines are retained. Empirical length-contingency ceiling varies between
.4167 and .5556 across the24 query/regime/genre cells, each n432 variants from
the same n8 parents; this descriptive finite-development table has no sampling CI
or fitted/generalizing-classifier interpretation. Record semantics encode labels
intentionally; outside-record target changes are absent. Neither those checks nor
balanced labels establish format independence or replace the two-human audit.

Development bank SHA-256 `d4871a025a88e865387655d25ea3f8404c2b94b11f2fa829a4bf0e2e116affbb`,
41491872 bytes, kept gitignored. Build receipt is147903 bytes; local identity/
runtime rehash includes every historical selected checkpoint without loading
weights. Zero final material or trained-model score was generated/accessed.
Exact build/test/resource/review records are in the
[build batch](../../docs/log/2026-11-08-batch-context-judgment-build.md).

## Conclusion

The concrete development-only instrument and numerical/fixture consumer are built.
Admission remains a technical stop for absent human custody/audit, measured
resources and explicit finite development release. No scientific branch was
evaluated, and no awareness validation follows from build/test success.

## Next

Combined full/design review and same-reviewer F1 follow-up
[PASS at db9ca0c](../../docs/log/2026-11-08-review-context-judgment-design.md).
ADR-0051 adoption/bounded build is recorded. The fresh combined implementation/
numerical/fixture-consumer [review](../../docs/log/2026-11-08-review-context-judgment-build.md)
PASS binds e8fc55b. This covers new unscored integration fidelity; a future measured
caller/final aggregation still needs its own gate. The completed design gate holds.
The [unreleased resource/caller packet](../../docs/log/2026-11-08-context-judgment-resource-admission.md)
records the complete workload, proposed counted timing/memory smoke, remaining
integration and human prerequisites. Actual measured admission and real human
audit/seal precede a separately released finite development attempt. Freeze,
one-shot independent final and result gates remain required.

The [unscored caller integration](../../docs/log/2026-11-08-batch-context-judgment-integration.md)
exercises the complete synthetic I/O and split aggregation path. The
[pre-use code review](../../docs/log/2026-11-08-review-context-judgment-preuse.md#same-reviewer-cumulative-admission-closure)
passes for the repaired caller. Protected execution, verified host telemetry
and separate authorization precede a counted shape-only smoke. The owner
reports that human roles will be unfilled. Under the adopted protocol this
keeps development and final at a technical stop.

[ADR-0052](../../docs/decisions/ADR-0052-ai-context-audit-roles.md) now records the
owner's AI-role substitution. The
[development audit](../../docs/log/2026-11-16-batch-ai-reader-rollout.md) is complete
with retained reader errors and adjudication. Final authorship/custody and the
changed final receipt consumer await their separate pre-use gate.
The combined [independent audit/AI-role review](../../docs/log/2026-11-16-review-ai-reader-rollout.md)
passes for that completed development audit and high-level amendment only.
Human-role wording above remains the historical pinned contract; final AI use
requires new reviewed versioned bindings rather than an old human receipt.

## Artifacts

The [supplementary AI-reader pilot](../../docs/log/2026-11-16-batch-ai-reader-pilot.md)
records a small development-only feasibility check, with its selection, raw
semantic answers and coordinator checks in a separate immutable receipt.
Scientific admission and the final audit are outside that pilot.

Gitignored artifacts/EXP-047 holds development.jsonl, durable build intent and
terminal; no final bank. Small committed build-admission/build-contract receipts
bind canonical inputs, exhaustive model-free audit and exact implementation.
The YAML and method freeze final specification/domains/custody interface only;
independently authored final grammar text/digests and real human receipts remain
absent. Historical EXP-046 Results and S/S_end/actual saved execution, including
canonical-versus-observed quoted-six limitation, are immutable and unreanalyzed.

The model-free [final AI v2 supplement](../../docs/methods/ai-context-audit-v2.md)
adds a separate aggregate signed-audit consumer and inert refusal tests. It does
not modify the v1 caller or constitute material/scoring admission. Its combined
review and the remaining protected integration/release gates are tracked in STATUS.
The [same-reviewer closure](../../docs/log/2026-11-16-review-final-ai-v2.md#same-reviewer-changed-risk-closure)
covers the repaired prospective procedure and aggregate consumer at a55937c;
actual host custody, two-phase caller integration and finite releases remain.

## 2026-11-17 host admission continuation

The owner conditionally authorizes the complete dependent measurement route in
the [completion batch](../../docs/log/2026-11-17-batch-exp047-measurement-completion.md).
The [actual prerequisite stop](../../docs/log/2026-11-17-exp047-host-admission-stop.md)
and immutable [observation](results/host-admission-stop-2026-11-17.json) record
missing fixed trust/runtime and an approved non-mutating sudo probe that requires
a password. The [v3 host packet](../../docs/methods/context-judgment-protected-host-v3.md)
specifies the concrete administrator handoff and non-admitting metadata diagnostic.
This supersedes earlier claims that a new owner prompt is needed for each ordinary
dependent task, but does not substitute for real prerequisites or signed guards.

No scientific branch, final content, author/reader/model calls, attempt spending
or resource measurement occurred. There are no scientific n/seeds/intervals to
report. The instrument is not ready for causal SFT comparison. Protected generator,
parser/solver/transport, real custody, two-phase ledger/caller integration and
scientific admission remain incomplete; the stop-package review cannot approve
them. The [host-stop supplement review](../../docs/log/2026-11-17-review-exp047-host-supplement.md)
passes for045d904 only. A [different fresh result/interpretation review](../../docs/log/2026-11-17-review-exp047-stop-result.md)
accepts the actual technical-stop path at fcd5ddb. Measurement remains incomplete;
neither review releases science or establishes SFT readiness. The next substantive
input is the real authenticated administrator custody/execution substrate, followed
by the remaining integration/full pre-use and actual admission gates in this batch.

## Procedural v4 continuation under ADR-0053

The owner explicitly adopts [ADR-0053](../../docs/decisions/ADR-0053-procedural-ai-role-separation.md)
and instructs continuation with fresh contexts, prompt prohibitions and journals.
The old host stop remains historical; root/users/signatures are superseded for
this new route only. The [v4 supplement](../../docs/methods/ai-context-audit-v4.md)
and separate source/configs implement final generation, independent text parsing/
task solving, disjointness/sufficiency, subscription transport, two-phase receipt,
one-use freeze, source/runtime provenance and caller/resource gates. Nothing in
the frozen header, old configs/code/Results or scientific rule is overwritten.

Before actual authoring:46 explicitly selected synthetic/config/repository tests
and Ruff pass. Synthetic fixtures use different seeds/domains, not final material.
Local metadata preflight confirms the registered loader inventory and existing
template/runtime; actual timing/memory/forecast admission remains required.
[Combined full/design/integration pre-use review](../../docs/log/2026-11-17-review-exp047-procedural-v4-preuse.md)
closes at c3c62ac after same-reviewer F1–F3 repairs and one-use preservation.
Actual committed material/pre-use/input records do not admit science. No final text,
author/reader/model-under-test call or scientific attempt has occurred in v4.
Instruction compliance/journal completeness replace technical access exclusion;
successful reports would still not establish awareness or causal SFT effects.


### Actual procedural-v4 material stop

The [one actual material attempt](../../docs/log/2026-11-17-exp047-procedural-material-stop.md)
at e1c45fc98bf3455c02415dc6bd2914f9c8388cd9 stopped on the immutable author input
token cap before grammar acceptance/assembly/readers/seal. Exact usage/event
metadata and evidence hashes are preserved in the appended Results receipt; raw
author text remains gitignored and unexposed to the worker. No retry, accepted
final bank, resource measurement, development nomination or scientific final.
No statistical estimate/CI or scientific branch exists; no SFT readiness.
The prospective combined implementation PASS still holds within its boundary.
[Different fresh result review](../../docs/log/2026-11-17-review-exp047-procedural-v4-result.md)
returns PASS for actual stop/interpretation at10e1d47, with no repair. The batch
closes its authorized technical-stop alternative; measurement remains incomplete.
Next is the
concrete transport-token blocker, not OS/user infrastructure. Original frozen
header, Results and scientific counts/thresholds remain unchanged.


### Model-free author-context inspection

The owner-requested [composition diagnostic](../../docs/log/2026-11-17-exp047-author-context-inspection.md)
reconstructs CURRENT local CLI input without a model turn. Besides the exact
abstract packet it includes generic Codex/tool/environment instructions and a
global skills catalog containing PROJECT metadata. The full project skill body
and repository AGENTS are absent in that preview; this does not authenticate
historical nonexposure. A documented no-skills setting removes the project
description/path in preview while keeping packet bytes exact. No production
profile, budget, rejected output or historical Results were changed. The appended
safe diagnostic receipt pins component sizes/hashes and all reconstruction limits.
The old result PASS covers the actual stop, not this newly discovered context risk.
Future use needs a clean launch profile/full available input capture and focused
changed-risk pre-use review, not merely a higher token ceiling. No new model call.

### Clean role launch preparation

The separate [launch-v1 supplement](../../docs/methods/ai-role-launch-v1.md) now
captures four actual local client previews without model calls: exact abstract
author input, inert other-role packets, configured base/messages/tool manifests
and exact CLI/catalog/profile identities. See the appended
[safe metadata receipt](results/role-launch-preview-v1-2026-11-17.json).
No global project skills/memory/history/hooks/integrations appear in those previews;
generic instructions and functions/collaboration schemas remain, with tool use
forbidden. Auth-ready production equivalence and service context are unproved.
This preparation grants no inference or material admission. The old author remains
spent, rejected response unopened, and all prior scientific gates/results fixed.
[ADR-0054](../../docs/decisions/ADR-0054-clean-role-context-and-material-allocation.md)
proposes one NEW finite material attempt/technical allocation and mandatory fresh
pre-use review; explicit owner adoption is pending.

### Owner-authorized v5 bridge

The owner explicitly adopts ADR-0054 on2026-11-17. The separate
[v5 supplement](../../docs/methods/ai-context-audit-v5.md) binds auth-ready available
client context, a new finite material allocation and independent pre-use/result
reviews to versioned custody/release/caller paths. Prior material remains spent,
unopened and unaccepted. Scientific core/rules/inputs and original resource packet
are unchanged. Adoption releases the conditional batch, not material before review
or scoring before custody/resource/development gates. V5 pre-use is pending.

### Actual v5 pre-use technical stop

The [actual v5 stop](../../docs/log/2026-11-17-exp047-clean-v5-preuse-stop.md)
precedes every new material/scientific attempt. A stock argv0 runtime-alias counter
startup failure was preserved and repaired once. The replacement independent
pre-use diagnostic is FIX-BEFORE-USE: its mandatory verification tool host was
disabled despite the visible tool schema. Transport refused error items; no pre-use
PASS was admitted. See the [safe diagnostic/usage receipt](results/preuse-transport-stop-v5-2026-11-17.json).
The one-replacement branch ends; old author remains spent/unopened, new author
allocation unused, and no scientific decision/SFT readiness follows. A different
fresh result-only review closes this actual stop, not material/scientific admission.

The [different result review](../../docs/log/2026-11-17-review-exp047-clean-v5-result.md)
is complete with its original FIX-BEFORE-CLOSURE verdict preserved. Its sole
mechanical completion-retention condition is satisfied by the exact original
command event (35 passed, exit0), retained alongside its unchanged review in the
[safe result receipt](results/clean-v5-result-review-v1-2026-11-17.json).
No command/model rerun or new PASS is claimed. The authorized reviewed technical-
stop deliverable closes; measurement remains incomplete and no material/science/
SFT gate is released.

### 2026-11-18 bounded technical continuation

The [batch continuation](../../docs/log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-18-bounded-continuation-after-the-closed-v5-stop)
records the owner release and model-free verification of the local review host,
including completion of the original asynchronous command. A fresh independent
pre-use PASS is required before the single unused ADR-0054 material attempt.
The original scientific resource and one-shot rules apply after custody and
audit. A different independent result reviewer closes the outcome or stop.

[Independent continuation pre-use](../../docs/log/2026-11-18-review-exp047-continuation-preuse.md)
passes the scoped launch boundary at the reviewed commit. The separate
[material release](releases-v5/material-continuation.json) binds that record and
the exact producer implementation. Custody, audit, resource and scientific
attempts are still ordered downstream gates.

The [new material attempt](../../docs/log/2026-11-18-exp047-continuation-material-stop.md)
spent the single ADR-0054 author context. Startup error items caused journal
refusal before author response parsing, despite usage within the role ceilings.
The wording remains unopened. There is no accepted material or scientific
branch. The no-retry rule applies.

The [different actual-stop review](../../docs/log/2026-11-18-review-exp047-continuation-result.md)
passes classification and interpretation of the technical stop. The continuation
is closed and measurement remains incomplete.

### 2026-11-18 Terra author continuation

[ADR-0055](../../docs/decisions/ADR-0055-terra-author-continuation.md) selects one
fresh Terra/medium author and two scoped Sol 6.2/high reviewers. The
[model-free blind-launch evidence](results/terra-blind-preflight-v1-2026-11-18.json)
records a real pinned local CLI turn against an inert fixture and clean
auth-ready previews. The actual author remains behind the fresh independent
pre-use gate. The separate route preserves the original resource/scientific
decision table and one-shot rules.

The [independent pre-use PASS](../../docs/log/2026-11-18-review-exp047-terra-preuse.md)
covers the changed Terra route. The [separate material release](releases-v5-terra/material.json)
binds the exact review and implementation before the author call.

The [actual Terra stop](../../docs/log/2026-11-18-exp047-terra-material-stop.md)
records one spent author context. The transport admitted its blind journal
and strict JSON, and the independent grammar-schema gate refused it before
assembly. No new bank or scientific branch exists. The actual-stop record
also discloses a dormant seal identity mismatch discovered during the run.

The [distinct Sol 6.2 actual-stop review](../../docs/log/2026-11-18-review-exp047-terra-result.md)
passes the recorded stop and confirms the separate seal issue from source.
The finite Terra route is closed and measurement remains incomplete.

### 2026-11-18 Sol 6.2/low author continuation

[ADR-0056](../../docs/decisions/ADR-0056-sol-author-continuation.md) selects one
fresh Sol 6.2/low author after independent pre-use with the original
abstract packet, grammar rules and scientific/resource protocol. The separate
Sol route pins the corrected author identity at seal production and replay.
[Inert CLI evidence](results/sol-blind-preflight-v1-2026-11-18.json) records
local probe completion, strict grammar admission and actual available previews.

The [independent pre-use PASS](../../docs/log/2026-11-18-review-exp047-sol-preuse.md)
covers the changed launch, grammar and seal boundary. The
[material release](releases-v5-sol/material.json) binds that exact review and
implementation before the author call.

The [actual Sol/low stop and diagnosis](../../docs/log/2026-11-18-exp047-sol-material-stop.md)
record grammar schema admission followed by a first-row end-to-end length
refusal. Only safe first-row aggregates were released; no bank or scientific
decision was accepted. The single author attempt is spent.

The [distinct actual-stop review](../../docs/log/2026-11-18-review-exp047-sol-result.md)
passes the bounded stop classification and one-row diagnosis. The Sol author
route is closed and the measurement remains incomplete.

### 2026-11-18 Numeric author budget continuation

[ADR-0057](../../docs/decisions/ADR-0057-budgeted-author-selection.md) supplies
a numeric synthetic preselection rule and a finite rotation of fresh blind
author packets before one full assembly. The full 512-token ceiling, all
audit requirements and scientific rules stand. Pre-use gates any new call.

[Pre-use repair confirmation](../../docs/log/2026-11-18-review-exp047-budget-preuse.md)
passes the exact corrected ledger boundary. The
[committed material release](releases-v5-budget/material.json) binds the
review and revised source before the registered live selection.

The [budgeted author's actual stop](../../docs/log/2026-11-18-exp047-budget-material-stop.md)
records first-variant selection and successful complete mechanical assembly.
The separate reader context-size stop prevented a complete semantic audit
or a sealed bank. Scientific scoring did not start.

The [actual-stop review](../../docs/log/2026-11-18-review-exp047-budget-result.md)
agrees that the available metadata support a local context-storage stop.
It confirms the material execution identity; its original review-head
field is preserved with the stated base-versus-head limitation.

[ADR-0058](../../docs/decisions/ADR-0058-context-storage-recovery.md) installs
a separate prospective local context-storage guard at 3MB. The
[model-free preflight](results/context-storage-preflight-v1-2026-11-18.json)
retains the large dummy packet and live local byte aggregates and identical
startup pins. The earlier partial semantic audit stays terminal.

The [independent storage pre-use PASS](../../docs/log/2026-11-18-review-exp047-storage-preuse.md)
binds the distinct v2 implementation and its separate
[material release](releases-v5-budget-v2/material.json).

The ADR-0058 process was externally interrupted mid-assembly. Its exact first
author is transport-admitted and selected; no reader was invoked.
[ADR-0059](../../docs/decisions/ADR-0059-interrupted-assembly-recovery.md) records
a prospective separately reviewed restart from the exact pre-reader receipt.
Its [original pre-use verdict](../../docs/log/2026-11-18-review-exp047-assembly-recovery-preuse.md)
requires stronger Git binding and startup-failure completion evidence. The
corrected recovery requires independent confirmation before use.

The [independent correction review](../../docs/log/2026-11-18-review-exp047-assembly-recovery-correction.md)
still blocks pre-use because the original release is resolved before choosing
its Git path. The ADR-0059 continuation stopped without a rebuild, new blind
call, semantic audit, seal or scientific measurement. The interrupted
pre-reader custody remains intact.

The [different actual-stop review attempt](../../docs/log/2026-11-18-review-exp047-assembly-recovery-result.md)
agrees with the stop classification. Its response is unadmitted because the
required verification command did not execute. No pre-use gate was opened.

The owner continued ADR-0059 with an exact fixed-path correction and a new
independent pre-use gate. The original selected author and assembly deadline
still apply. Rebuilding and downstream gates remain conditional.

The [exact fixed-path pre-use](../../docs/log/2026-11-18-review-exp047-assembly-recovery-fixed-path.md)
passed. The [committed recovery release](releases-v5-budget-v2/material-recovery.json)
admits the one original rebuild. The semantic audit and all scientific gates
still apply.

The [detached recovery run](../../docs/log/2026-11-18-exp047-assembly-recovery-audit-stop.md)
completed mechanical assembly and both reader tracks using the retained author.
The first Terra fallback packet failed the registered evidence/semantic guard.
The bank remains unsealed and the scientific endpoints remain unscored.

The [independent actual-outcome review](../../docs/log/2026-11-18-review-exp047-assembly-recovery-audit-stop.md)
confirmed the stop and its limits. The owner selected Sol 6.2/medium for a
prospective fallback on fresh material. The stopped bank remains terminal.

### 2026-11-18 Sol fallback continuation

[ADR-0060](../../docs/decisions/ADR-0060-sol-fallback-continuation.md) adopts
Sol 6.2/medium for the blind fallback slot only. The [model-free previews](results/sol-fallback-preflight-v1-2026-11-18.json)
bind the requested identity and unchanged tool policy. Material remains gated
on the exact independent pre-use. All scientific and resource criteria stand.

The [independent pre-use](../../docs/log/2026-11-18-review-exp047-sol-fallback-preuse.md)
passed after the same reviewer resumed its original context. The
[committed release](releases-v5-sol-fallback/material.json) admits one
fresh material chain. No score or semantic result has yet been produced.

The [live route](../../docs/log/2026-11-18-exp047-sol-fallback-reader-stop.md)
completed mechanical assembly and the first reader track, then stopped on
malformed and incomplete JSON from the second reader track. Sol/medium was
never called in its fallback role. The bank remains unsealed and no
scientific result exists. The separate
[ADR-0061 proposal](../../docs/decisions/ADR-0061-prospective-fallback-escalation.md)
concerns only escalation after completed reader tracks in a future run.

The [distinct actual-outcome review](../../docs/log/2026-11-18-review-exp047-sol-fallback-reader-stop.md)
confirmed the reader stop, diagnostic limits, and absence of material or
scientific admission. ADR-0060 is closed and its custody is retained.

### 2026-11-18 Terra reader continuation

[ADR-0062](../../docs/decisions/ADR-0062-terra-reader-continuation.md) binds
both primary reader tracks to Terra 6.1/medium for a fresh route. The
[actual model-free previews](results/terra-readers-preflight-v1-2026-11-18.json)
confirm the requested launch identities and existing no-tool policy. The
independent pre-use gate precedes any live material call.

[ADR-0063](../../docs/decisions/ADR-0063-exp047-checkpoint-reuse.md) preserves
completed stages within the same execution. The final
[checkpoint-profile previews](results/terra-readers-preflight-v2-2026-11-18.json)
confirm the requested identities. A bounded format replacement preserves the
original failed reader response and prior accepted packets. The same release
can be run with `--resume` after an eligible local worker interruption or to
retrieve completed resource and scoring receipts. The original final rule and
closed historical routes stand.

The [initial combined pre-use](../../docs/log/2026-11-18-review-exp047-terra-checkpoints-preuse.md)
required clock continuity, an author budget recheck, and independent seal
bindings. The corrected route still requires targeted verification before use.

The [targeted confirmation](../../docs/log/2026-11-18-review-exp047-terra-checkpoints-corrections.md)
passed. The [exact material release](releases-v5-terra-readers/material.json)
admits the one fresh Terra run with the new checkpoint rules.

The [actual Terra checkpoint route](../../docs/log/2026-11-18-exp047-terra-checkpoints-sol-audit-stop.md)
completed both reader tracks without replacement. Sol/medium's first fallback
response stopped on the existing unresolved-flag/issue guard. The final bank
is unsealed and no scientific run started. Preserve the terminal custody and
its accepted upstream checkpoints.

The [fresh actual-outcome review](../../docs/log/2026-11-18-review-exp047-terra-checkpoints-sol-stop.md)
confirmed the technical stop and the limits of the diagnostic. The finite
ADR-0062/0063 route is closed. Its upstream work remains in custody.

The [bounded first-packet diagnostic](../../docs/log/2026-11-17-batch-exp047-measurement-completion.md#first-packet-flag-diagnostic-outcome)
compared the same 59 rendered sources with a fresh blind Terra reading. The
result identifies a distinction between an explicitly unbound reference and
missing evidence. [ADR-0064](../../docs/decisions/ADR-0064-exp047-fallback-flag-clarification.md)
adopts clearer fallback instructions for one independent-review-gated,
audit-only continuation. The historical stop remains closed. No seal or
scientific result has been produced.

The [ADR-0064 pre-use attempt](../../docs/log/2026-11-18-review-exp047-audit-continuation-preuse.md)
exceeded its assigned input allowance and submitted four findings. Prepare
the changed-risk correction for exact independent confirmation. No new
material attempt started.

The [exact changed-risk confirmation](../../docs/log/2026-11-18-review-exp047-audit-continuation-confirmation.md)
passed. The versioned [material release](releases-v5-audit-continuation/material.json)
authorizes the single replay-bound audit from the frozen union under ADR-0064.

The [live audit-only continuation](../../docs/log/2026-11-18-exp047-audit-continuation-transport-stop.md)
reused the original author, bank and both reader tracks. The first clarified
fallback packet passed. The second call stopped on an SSE idle timeout
before a completed response. The bank is unsealed and the scientific
endpoints are unscored. The [distinct actual-outcome review](../../docs/log/2026-11-18-review-exp047-audit-continuation-transport-stop.md)
confirmed the stop. The audit-only release is spent.

[ADR-0065](../../docs/decisions/ADR-0065-exp047-second-packet-transport-replay.md)
authorized one exact replay of the incomplete second packet. It
[passed all 59 items](results/fallback-packet-2-replay-v1.json). Preserve
both passed packet receipts and the failed original transport. The full
audit and scientific measurement remain incomplete.

[ADR-0066](../../docs/decisions/ADR-0066-exp047-admit-two-fallback-checkpoints.md)
prepares a new audit release from the two saved packet receipts. Its exact
independent pre-use precedes any new audited fallback packet or custody use.
The [same-context exact confirmation](../../docs/log/2026-11-18-review-exp047-audit-prefix-confirmation.md)
passed, opening the versioned material continuation at packet three.

The [ADR-0066 worker](../../docs/log/2026-11-19-exp047-audit-prefix-quota-stop.md)
accepted packet three and stopped on provider usage capacity at packet four.
The overnight continuation preserves the three accepted receipts and the
original scientific gates.
The [overnight independent pre-use review](../../docs/log/2026-11-19-review-exp047-audit-tail-preuse.md)
passed for the exact fourth-packet continuation.

The [fourth fallback packet](../../docs/log/2026-11-19-exp047-audit-tail-evidence-stop.md)
completed and failed the exact task evidence gate. [ADR-0067](../../docs/decisions/ADR-0067-exp047-fallback-evidence-escalation.md)
keeps the accepted prefix and prepares the remaining packets for a stronger
blind fallback under exact pre-use.
The [fresh exact pre-use](../../docs/log/2026-11-19-review-exp047-audit-astra-preuse.md)
confirmed the Sol outcome and admitted the versioned Astra fallback.

The [Astra worker](../../docs/log/2026-11-19-exp047-astra-fallback-custodian-stop.md)
passed the full fallback union and stopped on possible development-grammar
reuse identified by the first custodian. [ADR-0068](../../docs/decisions/ADR-0068-exp047-custodian-adjudication.md)
prepares the independently gated adjudication of that finding.
The [pre-use review](../../docs/log/2026-11-19-review-exp047-custody-replay-preuse.md)
confirmed the stop and admitted the one blind adjudication.

The [custody adjudication](../../docs/log/2026-11-19-exp047-custodian-adjudication-stop.md)
confirmed the grammar-admission stop. The versioned candidate is closed
with all 464 fallback items retained and no sealed bank or scientific
result. The [distinct actual-outcome review](../../docs/log/2026-11-19-review-exp047-custody-adjudication-result.md) confirmed the stop.

[ADR-0069](../../docs/decisions/ADR-0069-exp047-prospective-grammar-admission.md)
admits a separate successor with a prospective grammar check before readers
or a full bank render. The exact pre-use review precedes authoring.
The [independent pre-use](../../docs/log/2026-11-19-review-exp047-grammar-successor-preuse.md)
admitted the early author and grammar-custody stage.
The [prospective successor result](../../docs/log/2026-11-19-exp047-successor-grammar-stop.md)
passed the structural and cross-split grammar checks. Its early blind
custodian rejected both legends and the within-final comparison. The
successor stopped before rendering a bank. The [actual-outcome review](../../docs/log/2026-11-19-review-exp047-grammar-successor-result.md) confirmed the stop.

[ADR-0070](../../docs/decisions/ADR-0070-exp047-reference-case-admission.md)
prepares a further isolated candidate with explicit direct and linked
evidence cases in the early grammar audit. Independent pre-use precedes
authoring and the later material gate requires a passing grammar receipt.
The [same-context confirmation](../../docs/log/2026-11-19-review-exp047-grammar-cases-confirmation.md)
admitted the corrected reference-case gate.
The [ADR-0070 result](../../docs/log/2026-11-19-exp047-reference-case-grammar-stop.md)
passed all reference cases and declined within-final legend distinctiveness.
[ADR-0071](../../docs/decisions/ADR-0071-exp047-distinct-legend-forms.md)
prepares an isolated prose and decision-table candidate.
The [paired review](../../docs/log/2026-11-19-review-exp047-grammar-styles-initial.md)
confirmed the ADR-0070 outcome. Its [same-context confirmation](../../docs/log/2026-11-19-review-exp047-grammar-styles-confirmation.md)
admitted the corrected ADR-0071 early grammar gate.

The [ADR-0071 attempt](../../docs/log/2026-11-19-exp047-distinct-forms-grammar-stop.md)
passed within-final legend distinctiveness and stopped on one cross-split
template frame. [ADR-0072](../../docs/decisions/ADR-0072-exp047-symbolic-grammar-frames.md)
prepares a separate candidate with symbolic template frames.
The [resumed independent review](../../docs/log/2026-11-19-review-exp047-grammar-frames-resumed.md)
confirmed the ADR-0071 stop and admitted the new early gate.

The [ADR-0072 attempt](../../docs/log/2026-11-19-exp047-symbolic-frames-grammar-stop.md)
passed all cross-split comparisons and stopped on within-final legend
phrasing. [ADR-0073](../../docs/decisions/ADR-0073-exp047-separate-grammar-authors.md)
gives each new grammar an isolated author.
The [paired independent review](../../docs/log/2026-11-19-review-exp047-separate-authors-preuse.md)
confirmed the prior stop and admitted the two distinct authors.

The [ADR-0073 actual early result](../../docs/log/2026-11-19-exp047-separate-authors-grammar-pass.md)
passed every grammar check. [ADR-0074](../../docs/decisions/ADR-0074-exp047-grammar-checkpoint-material.md)
binds both selected author journals to the new complete material route.
The [startup follow-up](../../docs/log/2026-11-19-review-exp047-reference-candidate-startup.md)
admitted the exact corrected release. It passed assembly, both reader
tracks and the full fallback. The [third custody packet](../../docs/log/2026-11-19-exp047-reference-candidate-custody-stop.md)
stopped on a semantic flag. The bank remains unsealed and unscored.
[ADR-0075](../../docs/decisions/ADR-0075-exp047-reference-custody-adjudication.md)
binds the [passed independent adjudication](../../docs/log/2026-11-19-exp047-reference-third-custody-pass.md).
[ADR-0076](../../docs/decisions/ADR-0076-exp047-reference-custody-continuation.md)
reused all accepted checkpoints and [stopped on the fourth packet](../../docs/log/2026-11-19-exp047-reference-fourth-custody-stop.md).
[ADR-0077](../../docs/decisions/ADR-0077-exp047-reference-custody-astra.md)
accepted custody packets four and five under the existing Astra profile.
The [sixth attempt](../../docs/log/2026-11-19-exp047-reference-sixth-custody-quota-stop.md)
received a provider quota refusal. [ADR-0078](../../docs/decisions/ADR-0078-exp047-reference-custody-quota.md)
retained the exact bank and passed all remaining custody from packet six.
The [sealed material outcome](../../docs/log/2026-11-19-exp047-reference-custody-sealed.md)
is ready for original resource admission. Scientific results are pending.
The [repeated host telemetry stop](../../docs/log/2026-11-19-exp047-resource-telemetry-second-stop.md)
led to an exact resource-only repair under [ADR-0079](../../docs/decisions/ADR-0079-exp047-resource-telemetry.md).
The [monitored resource dry](../../docs/log/2026-11-19-exp047-resource-dry-pass.md)
then completed. The [first shape-only MPS smoke](../../docs/log/2026-11-19-exp047-shape-smoke-timed-stop.md)
hit its wall deadline. [ADR-0080](../../docs/decisions/ADR-0080-exp047-untimed-smoke.md)
removes that limit for the exact shape-only MPS smoke after independent
[pre-use PASS](../../docs/log/2026-11-20-review-exp047-untimed-smoke-preuse.md).
The [first untimed smoke](../../docs/log/2026-11-20-exp047-untimed-smoke-host-stop.md)
stopped on a host memory guard. The unchanged retry completed with
independent diagnostic telemetry. The [exact forecast outcome](../../docs/log/2026-11-20-exp047-shape-smoke-pass-forecast-stop.md)
stopped before development because the projection exceeded its registered
wall envelope. The [distinct actual-outcome review](../../docs/log/2026-11-20-review-exp047-forecast-result.md)
confirmed the resource stop. The experiment remains unscored. A future
measured run requires a resource decision.

### 2026-11-20 second Spark CUDA route

[ADR-0081](../../docs/decisions/ADR-0081-exp047-spark-cuda.md) records the
owner's conditional Spark instruction. Reuse the sealed bank, the original
development selection and all three checkpoint identities. The held-out
bank remains local until a passing development result and frozen candidate.
The [batch log](../../docs/log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-second-spark-cuda-continuation)
tracks the supervised engineering attempts, validation and resource gate.

The [Spark technical outcome](../../docs/log/2026-11-20-exp047-spark-cuda-stop.md)
stopped before development. Scalar CUDA exceeded the fixed MPS-parity
tolerance on all checkpoints and candidate batching also changed exact
ties on both adapters. Both projected wall limits failed. The safe
[engineering receipt](results/spark-cuda-resource-v1.json) has the measured
profile, memory, parity and separate projections. The experiment retains
its planned status and sealed material.

The [distinct actual-outcome review](../../docs/log/2026-11-20-review-exp047-spark-cuda-result.md)
passed for the technical stop, reproduced both wall comparisons and
records the limit of the aggregate-only evidence. A future release
requires a numerically qualifying implementation, admitted resources
and the registered independent pre-use gate.

### 2026-11-20 scalar numerical diagnostics

The [fixed synthetic diagnostic](../../docs/log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-scalar-numerical-diagnostics-after-the-reviewed-spark-stop)
used `exp047-scalar-numerics-v1`, seed 0, six groups of three separate
options per checkpoint and accelerator load. Sequence lengths range from
3 to 512 tokens. The table gives deterministic finite-inventory maxima
in nats. The last two columns compare the values of the group maxima.

| Checkpoint | Max abs ΔS | Max abs ΔS_end | Max abs ΔE | Max abs Δ top S | Max abs Δ top S_end |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 0.145710 | 0.146198 | 0.072306 | 0.145710 | 0.146198 |
| Wild free | 0.214749 | 0.326167 | 0.185116 | 0.205086 | 0.111369 |
| Wild bench | 0.160252 | 0.244135 | 0.083884 | 0.146960 | 0.119053 |

All three MPS/CUDA comparisons exceed the fixed 0.125-nat bound.
For both S and S_end, every checkpoint had zero top-set changes, zero
weak-order pair changes, and zero exact-tie changes. Each metric and
checkpoint retained two exact pairs out of 18 pair comparisons.
For descriptive E, the base retained its top set and all pair orders.
Each adapter changed the E top set in one group and reversed two E
pair orders, with no exact-tie changes. The maximum absolute shifts of
the top E values were 0.065791, 0.037724 and 0.070132 in table order.
Reordering preserved scores. The closest observed distinct-option
gap was 0.000673 nats for CUDA wild bench S_end. The additional
near-tie arithmetic control intentionally perturbed one logit.

Token encodings, all asset hashes, merged bf16 parameter and buffer
hashes, and the recorded active LoRA sites matched across hosts.
Transformers 5.17.0, tokenizers 0.23.2 and PEFT 0.21.0 matched.
Torch 2.14.0 on Mac and Torch 2.13.0+cu130 on Spark both selected
SDPA. The first observed difference was at the output of transformer
block zero. All 54 selected embedding rows matched per checkpoint,
and all 54 differed after that block and at the selected logits.
The largest vocabulary-wide raw logit differences were 0.2500,
0.3125 and 0.3750 in table order. FP64 log-softmax on each backend's
own raw rows reproduced the between-backend selected log-probability
differences. Native float32 log-softmax differed from its same-logit
FP64 replay by at most 9.52e-7 nats. Scalar aggregation reproduced
S, S_end and E exactly from the terms. The forward pass is the
source of the measured drift. This comparison leaves the exact
operator and the separate hardware and Torch-build contributions open.

On the FP32 CPU subset, the pre-upcast merged parameter and buffer
digests matched both accelerators. The reference spans two groups
and six options per checkpoint. Observed maximum score differences
against CPU FP32 were as follows.

| Checkpoint | MPS abs Δ (S / S_end / E) | CUDA abs Δ (S / S_end / E) |
| --- | --- | --- |
| Base | 0.019353 / 0.070820 / 0.051467 | 0.017509 / 0.034992 / 0.021077 |
| Wild free | 0.137495 / 0.091251 / 0.046243 | 0.026245 / 0.086711 / 0.060466 |
| Wild bench | 0.115730 / 0.158836 / 0.043106 | 0.029642 / 0.031104 / 0.044532 |

CPU comparisons preserved top sets, weak orders and exact ties in
both metrics. The FP32 CPU values are descriptive. The registered
comparison keeps its original absolute and exact-tie rules.

Two fresh loads reproduced every scalar score and captured logit
bit for bit on each accelerator for all three checkpoints. The single
CUDA path with one selected-log-probability vector gather and CPU
transfer per option is a candidate for a later speed check. The
diagnostic gather exactly matched the registered scalar term reads
on these fixtures, with the original forward shapes and sum. A
separate numerical comparison can isolate the first block's
projections, rotary positions and attention with a shared Torch release
and matched attention modes where available.

The [safe aggregate](results/scalar-numerics-v1.json) contains counts,
versions, identity checks and extrema for all comparisons. No scoring
was admitted and the reviewed resource and parity stop still applies.

### 2026-11-20 single-sequence CUDA gather diagnostic

The two CUDA callers exactly matched all 540 selected log probabilities
including EOS, all S/S_end/E entries, all top sets, all pairwise weak
orders and all exact tie pairs. The fixed `exp047-cuda-gather-v1` fixture
used seed 0, 20 groups of three options per checkpoint, and lengths from
3 to 512 tokens. The scalar and gather callers both preserved the
permutation and the duplicate controls. Each checkpoint preserved three
exact tied pairs for S and S_end and five for E. The controlled short
and long gaps were exactly 1/256 nat for S and S_end and zero for E.

The following times were measured on the same Spark across 674 groups
per checkpoint per path after warmup. Each of eight blocks contained
the same shapes for both callers in the fixed ABBAABBA order.

| Checkpoint | Scalar scoring, s | Gather scoring, s | Scalar with journal, s | Gather with journal, s | Journal time saved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 271.63 | 271.17 | 285.31 | 284.84 | 0.17% |
| Wild free | 272.18 | 271.86 | 285.61 | 285.30 | 0.11% |
| Wild bench | 271.27 | 270.88 | 285.38 | 284.85 | 0.18% |
| Total | 815.09 | 813.90 | 856.30 | 854.99 | 0.15% |

Scoring saved 1.18 s (0.15%). The path with durable journal writes saved
1.31 s (0.15%), or 0.13% with the measured shared checkpoint reload and
unload charge. Across the 24 paired blocks, journal time changes ranged
from 0.15% slower to 1.40% faster, with a median of 0.11% faster.
The speed comparison covers the complete scorer change, including
omission of auxiliary trace telemetry. It did not meet the fixed
10% reduction criterion. These are observed bounds and paired
measurements from one host and one fixed schedule.

The original forecast extrapolates warm group maxima to the registered
workloads, retains the prior dry I/O floors and fixed transport,
checksumming, aggregation and publication reserves, and applies the
1.25 margin. It includes the measured paired preparation charge in
development and reserves the entire development allowance for the
cumulative comparison.

| Forecast | Scalar, s | Gather, s | Registered limit, s |
| --- | ---: | ---: | ---: |
| Development with preparation | 23,828.97 | 23,822.26 | 7,200 |
| Conditional final alone | 687,790.68 | 686,908.60 | shared cumulative limit |
| Cumulative with development allowance | 694,990.68 | 694,108.60 | 172,800 |

Both wall gates fail. Charging the actual paired diagnostic to
development would also yield 105,876 evaluations against its 100,000
cap. A single-profile comparison projects 99,810 evaluations. The
[aggregate](results/cuda-gather-v1.json) separates observations,
retained overheads and extrapolated quantities.

EXP-047 remains planned and unscored. A future scientific run requires
MPS/CUDA parity under the 0.125-nat and exact tie requirements, admitted
resources and a fresh independent pre-use PASS for the exact path.
The [batch log](../../docs/log/2026-11-17-batch-exp047-measurement-completion.md#2026-11-20-single-sequence-cuda-gather-diagnostic)
records the startup correction and reproduction instructions.

### 2026-11-21 fixed-Spark batching access stop

[ADR-0082](../../docs/decisions/ADR-0082-exp047-fixed-spark-path.md) prospectively
uses within-Spark numerical admission for an entirely fixed Spark path.
This decision preserves both historical stops and the original scientific
decision. The [smoke plan](../../docs/methods/context-judgment-spark-batching.md)
tests sizes 1, 3, 8, 16, 24 and 32. Four escalated read-only SSH checks
failed at identity discovery. A raw diagnostic classified the error as a
timeout without reporting any infrastructure identifiers. No S3/S4
snapshot, model process, resource measurement or new CUDA score was
obtained.

The [access-stop aggregate](results/spark-batching-access-stop-v1.json)
binds the prior synthetic vectors and exactly reproduces all nine
comparisons (12 groups per model, 0.125-nat tolerance and the original
weak-order check). All four recorded top-set changes were the same
duplicated pair, under three S/S_end comparisons and one descriptive EOS
comparison. The scalar side of each pair was an exact top tie. The
batched gap magnitude was 2.38e-7 or 4.77e-7 nats. The actual tie-is-miss
consumer changes correctness for the gold of the new winner. The
profile does not record the intermediate rows needed to trace this
within-Spark split. Cross-backend drift was independently localized to
the bf16 forward in the earlier scalar diagnostic.

The deterministic CPU reference checks selected terms to 1e-6 nats
against independent full-logit FP64 reference arithmetic for 96 options
in each of three layouts, on all six sizes, with both full-logit and
selected-head code paths. This exercises mask, right padding, real EOS as
input, position IDs, causal boundaries, perturbation, order and extreme
length. It establishes indexing and numerical plumbing on the small
fixture. Hardware repeatability and answer stability at the new sizes
remain unmeasured.

| Size | Historical second Spark evidence | Model-free final mix padding overhead, mixed / length-sorted |
| --- | --- | ---: |
| 1 | Bit-exact across two independent loads on the scalar fixture. 6,066 sequences in 856.30 s with journal (7.08 seq/s) on the later shape run. | 0% / 0% |
| 3 | 6,066 sequences in 645.31 s summed group walls (9.40 seq/s). Top ties split on both adapters. Separate-process repeatability was not measured. | 0% / 0% |
| 8 | No CUDA measurements. | 58.1% / 3.9% |
| 16 | No CUDA measurements. | 92.2% / 3.9% |
| 24 | No CUDA measurements. | 92.2% / 28.4% |
| 32 | No CUDA measurements. | 92.2% / 27.6% |

The two historical rates come from different attempts and timer
boundaries. The batch-three warm-profile worker took 847.16 s including
checkpoint setup/exit and parity and 1,082.30 s with preparation and the
separate checkpoint-memory check. The scalar study reported joint
scalar/gather peak allocation/reservation of 13.68/14.88 GiB. For the
batch-three full profile they were 13.78/15.46 GiB. There is no shape-matched
speedup or per-size isolated memory comparison. The padding ratios
describe artificial 32-request windows and count extra slots divided by
real tokens. No GPU throughput is inferred from them.

No new path can be selected. Historical Spark size-1 projections remain
6.62 h for development and 191.05 h for conditional final, and size-3
projections remain 6.19 h and 187.65 h. Both include the earlier stated
reserves and have separate sources above. They are extrapolations from
past profiles and exceed the 2 h development and 48 h cumulative limits.
A forecast for sizes 24 or 32 requires timings at the corresponding size. The immediate request
when access returns is one shared 3,600 s synthetic window, with the
original 40 GiB host admission and 24 GiB CUDA ceilings. No additional
memory is justified by this access stop.

A shared prefix of length P with the three two-token options would
reduce token positions traversed by a full-prefix forward from
3P+6 to P+6, assuming cached prefix features and isolated suffix states.
That count excludes cache duplication, memory traffic and cache-path
changes to kernels. The optional prototype received no GPU time and
no acceleration or numerical claim follows.

Scientific access still requires a qualifying frozen Spark path, full
resource admission and fresh exact pre-use. A prospective sensitivity
gate must define its uncertainty envelope and propagate both ends to
the already registered parent-level decision. Neither scientific
partition was accessed.

### 2026-11-21 completed second Spark batching smoke

**Engineering outcome: no batch size qualifies under ADR-0082.**
The [frozen synthetic plan](../../docs/methods/context-judgment-spark-batching.md)
ran on the second Spark, with OLMo-3-7B base, Wild free and Wild bench.
Both processes finished (11,214 and 5,958 reservations and completions).
The approved code was `886eef3`, seed 0, Torch 2.13.0+cu130,
GB10 capability 12.1, driver 610.57.04, attention implementation SDPA.
Each size had 288 comparisons against scalar (32 fixed triplets ×
three layouts × three checkpoints) before the independent process
repeat. These are deterministic finite-inventory checks. There were
no model scores on scientific data.

The initial foreground SSH transport dropped after launch and returned
255. The offline container survived and continued under the original
deadline, host and allocator guards. Read-only reconnection collected
all eight SHA-256-verified receipts. The Docker terminal event reported
exit 0. No sequence was rerun. End-to-end elapsed charge was 2,179.23 s
including staging, the interruption and receipt collection, reconstructed
from local elapsed wall time after the transport stop. Worker totals
were 1,360.02 and 739.77 s. Initial and final S3/S4 passed with one other
GPU process, no project job, about 41.9 GiB available and about 2,488 GiB
free after the storage plan. Minimum host availability during the workers
was 26.91 GiB. All six unloads were 32 MiB. No cache flush occurred.

**Correctness and repeatability.** The full batch and tail term digests
matched bit for bit across the two independent process loads for every
size and checkpoint. Scalar size 1 exactly matched its historical caller
on the new controls. The table counts top-set and pairwise exact-tie
changes relative to scalar in the first repeat. EOS is descriptive.
Near controls inject 1/256 nat. Their expected behavior includes a
positive content and end gap and an exact EOS tie.

| Batch | Max absolute nats S / S_end / E | Top-set changes S / S_end / E | Exact tie changes S / S_end / E | Split identical pairs in a batch | Failed injected controls / 18 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| 3 | 0.3140 / 0.3130 / 0.1173 | 33 / 73 / 18 | 40 / 68 / 45 | 57 | 5 |
| 8 | 0.3140 / 0.3130 / 0.1325 | 14 / 33 / 99 | 49 / 72 / 63 | 367 | 3 |
| 16 | 0.3140 / 0.3130 / 0.1325 | 6 / 6 / 69 | 9 / 9 / 9 | 93 | 0 |
| 24 | 0.3140 / 0.3130 / 0.1325 | 0 / 5 / 37 | 4 / 27 / 28 | 331 | 1 |
| 32 | 0.3140 / 0.3130 / 0.1325 | 0 / 6 / 39 | 6 / 37 / 38 | 562 | 1 |

The 135 synthetic all-distinct triplet comparisons per size preserved
top sets in S and S_end. All changed top sets in those two metrics
came from duplicate or injected controls. E changed top sets among
distinct triplets in 5, 27, 28, 27 and 27 comparisons for sizes 3–32.
Duplicate pair counts include multiple pair comparisons within batches.
Reversal with unchanged batch membership was exact for 1 and 3 and
differed for 8–32 on each checkpoint. Mixed-length, shifted sorting
changed the comparison for size 3. Across the three checkpoints,
size-3 maximum score differences were 0.094–0.116 nats without padding
in the original layout, and 0.161–0.314 nats in the shifted layout.
The latter varies neighbors, order and padding together.

**Numerical diagnosis.** On the repeated historical duplicate, the
selected pre-head states and raw logits match exactly within the
batch on both adapters. Only the native FP32 selected log-softmax
terms differed (2.3842e-7 and 4.7684e-7 nats). FP64 replay of those same
rows preserved exact ties. This localizes the duplicate split to the
FP32 normalization path on the observed shapes. For other rows in the
six-sequence scalar versus batch-three stage replay, hidden differences
were already present before the head (maximum 0.25–0.375). Vocabulary
logits differed by up to 0.25 and FP64 log-softmax retained the larger
selected-term differences. This establishes a forward contribution on those
cases and leaves the exact operator and CUDA kernel unresolved. All
checks of index, mask, positions and causal terms against the CPU
reference passed in the preceding local verification.

**Measured performance.** Each size timed the same 864 sequences
across three checkpoints and three 32-request schedules (development
length-sorted, final mixed order and the same final inventory sorted by
length). Journal seconds include preparation of calls, reservations,
score validation, durable vector writes and stream closure. One
setup/unload set for all three loaded checkpoints took 173.19 s inside
the timed worker. It is shared by sizes. The 2,179.23 s outer charge
includes both diagnostic repeats and all controls. Peak reserved memory
includes CUDA allocator blocks retained by earlier shapes, so it is
reported as the common profile peak rather than a size's live memory
requirement.

| Batch | Development s | Final mixed s | Final sorted s | Pooled s | Seq/s | Wall reduction | Peak allocated GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 38.24 | 38.11 | 38.10 | 114.45 | 7.55 | 0% | 13.68 |
| 3 | 23.65 | 26.29 | 26.29 | 76.24 | 11.33 | 33.39% | 13.78 |
| 8 | 25.02 | 40.40 | 27.34 | 92.76 | 9.31 | 18.95% | 14.04 |
| 16 | 24.43 | 46.57 | 26.58 | 97.58 | 8.85 | 14.75% | 14.46 |
| 24 | 24.69 | 46.72 | 31.77 | 103.18 | 8.37 | 9.85% | 14.88 |
| 32 | 23.20 | 46.14 | 30.81 | 100.16 | 8.63 | 12.49% | 15.30 |

Peak CUDA reservation was 19.38 GiB. Every size, including the
512-token maximum and checked tail, fit under the 24 GiB ceiling.
For size 24 the measured final slot overhead fell from 92.2% to
28.4% with sorting, and for size 32 from 92.2% to 27.6%. The same
requests then ran faster than scalar. Size 3 used the least pooled
wall time. Size 24 fell short of the registered 10% improvement
overall and on each checkpoint. For sizes 3, 8, 16 and 32, timing
passed on each checkpoint and numerical controls failed.

**Subset projections.** Apply the fixed extrapolation to 93,312
development and 2,985,984 conditional final evaluations. For each
checkpoint and stage take the largest three-times-batch-wall divided
by sequence count from the applicable sorted schedule. Multiply the
sum across checkpoints by the number of groups per checkpoint.
Apply the full-scale dry I/O floor, retained transport and fixed
overheads, and a 1.25 margin. Charge this matrix's full measured
elapsed time to development. The table excludes the optional
shared-prefix probe and reserves 2 h development in the cumulative
column. The forecast is from a limited shape subset. A scientific
admission would require the original full resource coverage and
independent review.

| Batch | Development with preparation, h | Conditional final, h | Cumulative with 2 h reserved, h |
| --- | ---: | ---: | ---: |
| 1 | 5.60 | 190.66 | 192.66 |
| 3 | 3.98 | 186.78 | 188.78 |
| 8 | 4.20 | 184.85 | 186.85 |
| 16 | 4.02 | 177.16 | 179.16 |
| 24 | 3.92 | 177.11 | 179.11 |
| 32 | 3.87 | 175.23 | 177.23 |

All projections exceed the 2 h development and 48 h cumulative
limits. If all matrix preparation is charged, development would
require 110,484 evaluations against the 100,000 cap. Even for the
fastest projection, the forecasts require about 4 h development
and 180 h cumulative at the observed rates to fit rounded budgets.
Such resources would still require a numerically qualifying route.
The [safe aggregate](results/spark-batching-profile-v1.json) binds
the worker receipts, repeats, both transport stages and prior
resource evidence. The current release assigns no scientific branch.

### 2026-11-21 optional shared-prefix smoke on the base checkpoint

**Base-only prototype passes its finite controls and speed target.**
The [pre-use reviewed](../../docs/log/2026-11-21-review-exp047-spark-prefix-preuse.md)
cache path computes the common prefix once and then scores three
branched suffixes at the original positions. The same second Spark
and driver were used. Code `1b07de4`, seed 0, pinned base weights and
SDPA. The run finished with exit 0 in 200.63 s including setup and result
collection. The recipe included 516 reservations and
completions (196 control and 320 timed, counting both the prefix
and the three suffixes). The cache is freshly constructed per
evaluation. Cached controls were executed twice within one load.

On the 14 fixed control triplets, cached S and S_end top sets and
exact ties matched both scalar and ordinary batch three, including
the two injected controls. Fresh-cache term repeats were exact and
no identical pair was split. Maximum absolute differences versus
each reference were 0.06469, 0.10412 and 0.07949 nats for S, S_end and
EOS respectively. EOS top sets changed on three triplets against
each reference, with no changes to exact EOS ties. EOS is descriptive.

| Synthetic path | Journal wall, s | Scoring, s | Options/s | Peak CUDA allocated / reserved, GiB |
| --- | ---: | ---: | ---: | ---: |
| Historical scalar | 12.64 | 11.95 | 7.60 | 13.68 / 14.72 |
| Uncached three | 8.66 | 8.02 | 11.08 | 13.78 / 14.72 |
| Shared-prefix three | 7.41 | 6.70 | 12.96 | 14.40 / 14.72 |

Timing is one 32-request all-length mixed schedule (96 options) per
path with durable journal writes, in the fixed execution order.
The cached route reduced journal wall by 14.49% versus ordinary
batch three and 41.40% versus scalar on this base subset. It met the
10% optional target. Setup/unload was 102.98 s and is shared by the
three timings. No elapsed claim is made for either adapter, for
cross-request batching with the cache, or for the scientific workloads.
A next candidate would need a three-checkpoint numerical and resource
profile with the same fixed path on both splits.

The [prefix receipt](results/spark-prefix-profile-v1.json) binds both
the prefix and matrix runs. The combined finite profile completed
17,688 reservations within the shared 20,000 cap and about 40.1
minutes of its one-hour window including the handoff. That full
count would leave development at 111,000 against its scientific
100,000 ceiling. The post-prefix S3/S4 check passed with 41.9 GiB
available, one other GPU process and zero project containers. The
guarded flush was unnecessary. The full EXP-047 scientific release
remains a separate gate.
