# 2026-11-03: causal training-intervention design handoff

**Who:** Codex coordinator; fresh-session worker follows project OpenAI Sol/high role default.
**Scope:** B-2026-11-03-causal-training-design, owner-selected next direction under ADR-0031. Initial design-only scope and subsequent build/training/ADR-0041 releases are recorded in dated entries; no implicit historical release.

## Owner decision and adoption

After the Astra direction review at `8d273d9`, the owner explicitly rejects prioritising a manuscript or treating the current scoped result as the final research deliverable. Keep existing findings as intermediate evidence and continue the project. The owner accepts focusing on review item2, a causal intervention in training, and agrees to defer new context pilots and SFT launches while preparing it. This adopts a work direction, not a response-reassignment method, recipe change, endpoint, desired sign, seed count or training budget. No historical conclusion is changed to satisfy the owner's assessment of its usefulness.

Initial checkout clean at `8d273d9`. Read STATUS/linked review, AGENTS, relevant Stage3 plan/REGISTRY and ADR-0031. No experimental model, observer or inhibitor active. Existing W/C/recipe/Results and sealed validation remain frozen.

## Objective, finite scope and resources

Prepare one concrete causal-training design and feasibility packet that distinguishes substantive explanations of the common negative W shift. Original responses versus a prospectively fixed response reassignment is the leading example to evaluate, not a selected scientific procedure. Establish what response-pair alignment changes and what remains bundled (coherence, difficulty, optimisation). Do not label it an isolated effect of all generic SFT or of response learning. If the example cannot identify a useful contrast, compare at most one better bounded alternative; report a finite design failure if neither is informative rather than launching an open-ended control search.

One bounded design pass, at most3,600localCPU seconds for source/metadata/token-accounting or meaningful engineering checks; existing authorised local evidence only. Read-only access/budget readiness checks may use already configured authorised routes, without new deployments, jobs, downloads, spending, credentials or network-setting changes; otherwise mark access unknown. No new model inference, probe fits, validation scoring, SFT or generated/rewritten training data in this batch. Do not reserve an experiment until a concrete scoring/build scope exists; follow REGISTRY-first reservation when it does. Source package tests only if new numerical engineering is actually introduced. No agents except one required fresh OpenAI Sol/high full/design/integration gate when the concrete deliverable is ready; this is not another Astra review. Unknown training resources/precision are prerequisites to resolve, not permission to assume cheapness or launch a tiny surrogate as evidence about7B.

## Required deliverable

- One selected question, intervention, control and causal estimand; state which possible outcomes distinguish which explanations and which explanations remain observationally bundled.
- Known evidence and chronology from EXP-017–023/029–035, including existing EXP-018 trajectories and EXP-019 scaffold/stem work. Conditional direction dependence from parameter controls does not explain the training origin of that direction or repair NC2/C5.
- Explicit loss-token, optimizer-step, packing, truncation, sequence/order, initialization and checkpoint/training-seed comparability. A shared prompt/response marginal alone is insufficient. Never reuse historical arms as matched controls if a new scheduling/recipe makes them incomparable.
- Prospective predictions/alternative outcomes/uncertainty, meaningful precision and seed requirements, interpretation of null/inconclusive outcomes and finite technical/scientific/resource stops. No sign selection, absence/equivalence claim from failed positive criteria, or post-outcome target substitution.
- Measured file/resource evidence and honest unknown access/compute estimates; no unsupported claims of feasibility. Tiny engineering smoke does not establish the scientific7B effect.
- New consequential definitions/recipe/scheduling/estimands receive separate ADR/configs/new EXP as applicable; never edit the old frozen recipe or Results. Record the plan change when it becomes concrete. Review before scientific use and no new training merely from this handoff.

This is a runnable handoff and scope, not the completed causal protocol. Exact protocol/pre-registration/build package is the next session's work. Any eventual measured training needs the concrete reviewed design and its own explicit finite compute envelope; no routine approval needed for authorised design/repair/recording work.

## Astra handoff completion

Owner asked whether Astra had left a ready fresh-session prompt. Its original review gave a design direction, not a launch prompt. Coordinator reused the same Astra context for a short text-only handoff completion, supplying the owner's selected priority; no new review/research/tools/files/numerical checks/delegation by Astra. The resulting Russian prompt is returned in owner chat. Its essential instructions are the finite scope and deliverable above. Use ordinary project Sol/high for the worker; do not routinely invoke Astra again.

## Next task / disposition

Fresh session reads STATUS and this log first, then AGENTS/relevant plan/REGISTRY and the Astra review. Record working tree and proceed through design/feasibility without another owner release. Produce the concrete packet, scoped checks, STATUS/log update and Conventional Commit; required fresh OpenAI gate before any new scientific use. Repository files English, owner report Russian. **Disposition: continue in fresh session, design only.** Current session records owner direction/handoff; no new experiment is running. Checks/commit follow below.

Handoff verification: scoped offline `make check` PASS (Ruff272files,14repository/config tests); `git diff --check` clean. Owner-choice/priority/handoff records only, no scientific source/result/config edits or new scores. Conventional handoff commit follows; no pre-existing working-tree edits.

## 2026-11-03: concrete design and local feasibility pass

Worker: OpenAI Codex, requested primary Sol/high role; exact backend identity not independently attested. Start `66b928d4fa381f504a026cc920d3b71b5ad1b1b9`, clean checkout; single writer. Read STATUS/batch, AGENTS, Stage3 plan/REGISTRY, Astra assessment, relevant ADRs and original trajectory/scaffold/endpoint/direction records. Applied personal-context skill for workflow preferences only, not scientific evidence.

Deliverable: proposed ADR-0040 and `docs/methods/prompt-path-training-design.md`, linked from the plan. Reject reassignment as a clean alignment test; select the sole bounded alternative, removal of the prompt-content attention path during training with identical sequences/labels/schedule. Explicit first-answer/header leakage guard, total-effect estimand, mediator limits, paired seeds, precision criterion and finite failure branches. No executable config/EXP until adoption and a concrete authorized build scope; no frozen file/Results/data edit.

Feasibility checks: local prepared-arm SHA/size comparison with saved manifest, five existing accounting summaries, cached base safetensors header dtypes/sizes and local free disk. Exact measurements are in the packet. Scratch `/private/tmp/causal-design-20261103`; initial uv default-cache access denied, safely rerun offline with temporary UV_CACHE_DIR. No model load, new scores/tokenization/validation, network call, download or remote command. Source/metadata work well below3,600localCPU seconds (under60 including checks so far). Training time reference is hundreds of machine hours for the proposed seed set, not a cheap-run claim. Remote access, new graph speed, precision and storage envelope remain unconfirmed.

Next: commit concrete design/checks, then one fresh OpenAI Sol/high full/design assessment under local review-step, with exact commit range and no inherited conversation. Parent pauses writes during reviewer ownership. No integration exists to certify; its pre-use gate remains mandatory before later use. Disposition: review; no training release and no routine Astra call.

## 2026-11-03: independent design gate completion

Fresh OpenAI Codex reviewer, requested Sol/high (backend not independently attested), reviewed exact range `66b928d4fa381f504a026cc920d3b71b5ad1b1b9..14ce768838f19efc18ebf947179b85b8bfdbf790`; [distinct record](2026-11-03-review-prompt-path-design.md). Same review resumed after a usage interruption; parent remained paused, checkout clean. **PASS for design assessment/full identification review only**, no material fixes. No numerical integration exists or is certified. Shared provider/possible family limits disclosed. Independent verification covered estimand, all-layer/header first-answer path, mediation/metadata limits, historical trajectory/scaffold evidence, paired exposure/seeds/uncertainty, metadata/digests and resource/precision arithmetic. No new model/data scores, tokenization, validation, inference, SFT, network calls or scientific edits.

Disposition: design-only deliverable and its required review complete; practical feasibility unconfirmed. Next prerequisite resolution remains within the finite direction: current access/precision/storage and measured finite resources, then explicit consequential adoption/build scope, REGISTRY-first EXP/config and tested integration gate before any use. No owner action now, no automatic training release or fallback search.

Final checks PASS: offline scoped `make check` with `PYTEST_ADDOPTS='-q tests/test_repo_consistency.py tests/test_config.py'` and temporary UV_CACHE_DIR; Ruff lint/format272files, all14repository/config tests. `git diff --check` clean. Review work comfortably within300localCPU seconds, no experiment artifacts modified. Review commit contains only the distinct review record and STATUS/batch handoff; parent resumes as single writer after it. No pre-existing edits to preserve.

## 2026-11-03: feasibility follow-through scope

Owner asked who performs the remaining check and identified the premature worker stop. Primary worker resumes the already authorized feasibility pass from clean `87effb5`; no additional scientific or compute release inferred. One writer; no new reviewer. Finite scope: at most300additional localCPU seconds within the original3,600 ceiling, one configured read-only Spark inventory (sandbox transport retry only if needed), local artifact-size census and analytic assessment of what precision can be supported without new graph outcomes. No network/access-setting changes, jobs, deployments, downloads, tokenization, model loading, inference, validation, fits or SFT. No weight/content/secret output; only sanitized resource metadata. Finish with confirmed versus unresolved prerequisites and a finite feasibility disposition, not another candidate or automatic pilot. Existing design review remains valid; no new numerical/scientific integration will be introduced.

Follow-through completed by the primary OpenAI Codex worker; requested Sol/high role, exact backend not attested. [Measured evidence and finite disposition](../methods/prompt-path-training-design.md#feasibility-follow-through--2026-11-03) are the source of truth. The existing read-only Spark route succeeds outside the sandbox; image pins/shard sizes agree. Current memory admission fails, historical-layout local retention exceeds free space, no allowed blocked-arm evidence supports the precision assumption, and the full finite time envelope is not established. Historical full-chain arithmetic explicitly includes capability jobs and leaves extraction/new-graph/overhead unknown. No secret/content output, model outcomes, jobs, platform switch, flush or cleanup. Scratch access receipt/script and metadata arithmetic remain under `/private/tmp/causal-design-20261103`; no scientific results generated. Additional localCPU work under60seconds; within both scoped ceilings.

Disposition: **done for the bounded design/feasibility deliverable; feasibility stop before build/use**, not a scientific outcome. No further automatic candidate, pilot or polling; no owner action assigned for this completed pass. Reopening requires concrete changes to unsupported resource/precision prerequisites and its explicit finite scope. Original review remains design-only; numerical integration review remains mandatory when an implementation exists. No repeat scientific review needed for this read-only monitoring/resource update, which changes no design or rule.

Closure checks: offline scoped `make check` PASS (Ruff lint/format272files;14repository/config tests), `git diff --check` clean. Only method feasibility addendum, STATUS and this batch log changed; original configs/REGISTRY/Results untouched. Conventional closure commit follows; no pre-existing edits preserved.

## 2026-11-04: owner-requested feasibility recheck after model removal

Owner reports removing the four released DPO/final OLMo models and asks to reassess experiment feasibility. Reopens read-only resource assessment from clean `6d595fd`; one writer, no new model work or execution release. Scope: one Spark inventory via the established route, current local free-space/cache/template/base metadata and bounded read-only investigation if removed cache bytes have not become free; at most300localCPU seconds. No deletion, trash emptying, snapshot modification, flush, model loading/forward, validation, training, downloads, new scientific rule/config/EXP or reviewer. Existing precision/integration prerequisites remain in force. Record what the cleanup actually changed and update the finite feasibility disposition.

Completed recheck: [dated evidence/disposition](../methods/prompt-path-training-design.md#feasibility-recheck-after-owner-cleanup--2026-11-04). Four owner-removed model caches confirmed absent, expected disk gain not observed by df; Trash unreadable and cause unconfirmed. Spark inventory fails closed on unreachable transport; no current memory claim. Existing layer-selective extraction and ZIP entry metadata establish a smaller prospective L16-only storage candidate, without changed endpoint or cache/config mutation. This reduces the storage planning burden but is not consumer integration/adoption or a training-time reduction. Precision/full envelope/new graph gates remain. No new scores/validation/training/deletion or reviewer; no revised scientific rule. Scratch read-only inventory receipt `/private/tmp/causal-feasibility-20261104/access.json`; additional CPU well under300seconds. Disposition: finite reassessment done, end-to-end experiment not launch-ready; no automatic continuation into a pilot or monitoring.

Recheck closure: offline scoped `make check` PASS (Ruff272files;14repository/config tests), `git diff --check` clean. Only STATUS, method resource addendum and this batch log changed; clean initial tree, frozen inputs/Results/configs preserved. Conventional commit follows.

## 2026-11-04: cache sufficiency clarification

Owner emptied Trash and queried whether full caches are needed. Clean start `0b70d94`, one writer. Read-only source check of the primary matrix/readout consumers and current df; no inference, fits, scores, model/tensor loading or new review. [Method clarification](../methods/prompt-path-training-design.md#cache-sufficiency-clarification-after-trash-emptying--2026-11-04) records the freed disk, limited L16 sufficiency and the value of retaining full caches for future diagnostics. Earlier L16-only storage was a candidate, not an adopted protocol. With current room, recommend budgeting full caches subject to complete peak accounting; fixed primary W/L16 and all gates remain. No policy/config/artifact change or deletion. Monitoring/editorial clarification only, no scientific review trigger or new experiment.

Checks PASS: offline scoped `make check` (Ruff272files;14repository/config tests), `git diff --check` clean. STATUS/method/batch records only; no pre-existing edits or experimental changes. Conventional clarification commit follows.

## 2026-11-04: owner starts bounded build with full caches

Owner chat (translated): "Then let us keep full caches. Start." Adopt full-layer/both-position new fit/C cache retention and begin implementing the reviewed prompt-path intervention. This authorizes bounded engineering preparation, not an unconditional release of measured training or a waiver of precision/resource/review gates. Initial checkout clean at `917c206`; one writer. Scope: dataclass/config, strict header/packed-mask consumer, paired accounting admission and meaningful synthetic unit checks; reserve an engineering smoke EXP before its files. At most1,800localCPU seconds, no downloads/deployments, no 7B forward/SFT, no new W/validation scores or locked data use. Synthetic stand-ins are allowed for numerical tests; any actual-model smoke requires its separately frozen engineering procedure and fresh pre-use review. One fresh OpenAI Sol/high combined integration/build review when the concrete build is ready; no Astra and no coding delegation. Before using a new training graph, resolve boundary/consumer parity; before measured training, resolve current platform admission, full peak/time envelope and prospective precision risk. Eight paired seeds and L16 primary remain unchanged. No automatic scientific run follows a build PASS.

Build prepared: separate strict dataclass/config, header-boundary/mask consumer wired into
`train_rows` through an optional builder (legacy default unchanged), write-once header/token
audit CLI, and EXP-036's registered random two-layer OLMo CPU smoke. Synthetic tests cover
independent packed island/causal oracle, malformed headers, indirect first-answer path,
prompt-state gradients and exact open trainer-loop parity with preserved target/LR exposure.
Cached-tokenizer admission passed all selected examples at the frozen target/input counts;
receipt in EXP-036 results, no user text printed. No model weights/C/probe/validation used.
One unit test initially passed an extra labels keyword into its synthetic stand-in; corrected
the stand-in signature, no numerical design change. Ruff formatting/import issues repaired.
Actual random OLMo outputs still unread; package procedure/config committed before pre-use
review and its one allowed run. This smoke tests architecture/SDPA/checkpointing, not7B/LoRA.
Full-cache provisional peak allocations recorded in method; actual throughput/precision and
measured-run envelope remain unknown. Parent pauses writes after build commit for one fresh
Sol/high reviewer; no repeated full direction review or coding delegation.

Pre-gate self-check PASS: `make check` scoped to prompt-path/trainer/config/repository tests
(35tests; Ruff278files), final `git diff --check` clean. Header/token audit executed once into
`artifacts/EXP-036/admission-v1.json`, copied byte-for-byte to the experiment's small results.
Random OLMo smoke has not executed. Its script claims a write-once attempt before model work,
so even crash/resource-stop cannot silently repeat the same output path. New-seed accounting,
actual7B/LoRA integration and training-run release remain explicitly unfinished.

## 2026-11-04: independent numerical/build and random-smoke pre-use gate

Fresh OpenAI Codex reviewer, requested Sol/high (backend not independently attested),
reviewed exact range `917c2068d9e46abf624ad17a73f4e7dfafb1823b..d4494f50f6517e192c15a6333ded65ad7c009844`;
[distinct record](2026-11-04-review-prompt-path-integration.md). Clean initial checkout,
parent paused; reviewer sole writer of records. No personal memory/inherited worker context
or delegation. Shared provider/possible family limits disclosed. **PASS for synthetic
numerical/build integration and exactly the registered EXP-036 random CPU OLMo smoke
pre-use gate.** No material fix. Previous14ce768full/design review retained, no new full
review trigger or Astra call.

Independently inspected strict boundary/mask, shifted first-answer and indirect paths,
actual `train_rows` consumer/order/target denominator/LR parity, separate graph/cache config,
unchanged recipes, saved admission metadata, local OLMo3/SDPA mask route and fixed smoke
criteria/write-once attempt/hard60CPU-second cap. Extra synthetic two-layer propagation
rejects answer-only leakage; malformed coverage/length cases reject in both conditions.
Receipt artifact/committed copy matches byte-for-byte, SHA256 `3b1d44e...139aa525`,
and its census agrees with saved manifest/five accounting reports. No repeat tokenization,
user-text output, model load/forward, smoke, scientific score, validation, remote/network
call, download or frozen input/result/recipe edit. Extra calculation CPU1.01seconds.

Disposition: primary worker resumes as sole writer, records hash and executes one fixed
random CPU smoke, then verifies its receipt within this same engineering batch/reviewer
context if needed; no automatic second fresh/full reviewer. This is not a decisive
scientific run or final validation. Deterministic eight-seed accounting may continue
within the original cap: reproduce historical0–4packed digests/ledgers exactly or stop,
report5–7metadata, and share rows/schedule across O/B. Source inspected, not yet executed.
Production runner graph wiring, actual7B/LoRA,
new-seed accounting/pairing, precision, current resource/peak admission and measured release
remain unfulfilled. PASS cannot release7B/W/SFT. Owner action: none for authorized smoke.
Final offline scoped `make check` PASS (Ruff278files;35prompt-path/trainer/config/repository
tests); `git diff --check` clean. Timed tests/check CPU5.82seconds plus scratch1.01seconds,
comfortably within300CPU seconds including source reads. Only distinct review/STATUS/batch
records changed. Review commit follows; no pre-existing edits to preserve.

## 2026-11-04: smoke execution and guarded production-library wiring

After pre-use PASS `6193bb7`, recorded source hash `d4494f5` and ran exactly the registered
default EXP-036 random CPU attempt. All fixed criteria pass; immutable receipt/engineering
interpretation in EXP-036 Results. The library's out-of-vocabulary default EOS warning is
unused in the explicit-label forward/CE procedure; no generation or retry, no config repair
after outputs. Frozen smoke header/config/source version and receipt remain the record.

Continued authorized build into `run_sft` and opt-in CLI graph wiring: exact recipe/layout/
seed/source/template/budget guards before model use, full-header checks, recorded graph
condition and initial trainable-state digest, local-only pretrained loading for the new
graph. Legacy defaults preserved; synthetic end-to-end consumer tests verify differing
open/blocked losses at identical targets/LRs and matching initialization digests. CLI rejects
missing conditions and partial primary graph runs; no actual job launched. These changed
risks require targeted re-review in the existing reviewer context before use, not a second
fresh/full direction review. Actual7B/LoRA/bf16/GB10 remains untested.

Deterministic eight-seed accounting is running with unchanged package functions and a shared
rows/schedule blueprint per pair. Initial scratch harness mistakenly read a summary as a
full report (`KeyError: provenance`); no numerical mismatch or receipt was produced. Corrected
the reference to the actual immutable EXP-020 run accounting. Historical0–4digests/step ledgers
now reproduce exactly; completing new5–7metadata under the fixed CPU cap, no model forwards.

One read-only Spark admission probe now succeeds: image/base-shard-size pins match, but
available memory remains below training/capability thresholds. Source of truth for updated
resource metadata will be the method addendum; no flush/process changes, jobs or monitoring.

Eight-seed admission completed: immutable small receipt in EXP-036 Results; completed process
CPU682.88seconds. All historical0–4packed hashes/full ledgers exactly match actual run reports,
new5–7metadata admitted, all244steps and exact per-pass/trained targets. No numeric mismatch,
reselection, dropped target or truncation. No source/data/model regeneration. Header/metadata
receipts are engineering admission, not new scientific validation. The shared blueprint flag
describes future paired inputs, not already executed paired7B runs. Additional `run_sft`/CLI
source changes and their synthetic positive/guard/initialization-hash tests require targeted
changed-risk review in the same reviewer context; preserve the executed smoke atd4494f5.

Post-extension self-check PASS: offline scoped `make check` (50prompt-path/trainer/pilot/
strengthen/config/repository tests; Ruff278files), `git diff --check` clean. Actual random
smoke was never repeated. Parent commits source/results, then pauses writes for the same
reviewer's targeted extension/engineering completion check. No new independent full review
or scientific model work. Core compute/resource/precision limits are not waived by tests.

## 2026-11-04: same-reviewer engineering completion

Existing OpenAI Codex Sol/high reviewer context resumed for exact range
`6193bb7d2082fd5fd1a7c34674be8add45c108ac..d9962228d1e617a5b35f13586fd7e95b575eb0a7`;
[same distinct review, completion addendum](2026-11-04-review-prompt-path-integration.md#same-batch-completion-and-changed-risk-check--2026-11-04).
Parent paused writes, clean checkout, no new reviewer/delegation/personal context. **PASS
for guarded library/CLI synthetic integration and saved EXP-036 receipt verification.**
No material fix; corrected only stale seed-accounting Next wording below the frozen header.
Previous scientific/full review retained; no new full-review trigger.

Independently verified saved smoke criteria and historical0–4packed/full-ledger hashes from
actual immutable run reports;5–7receipt metadata checked without repeating accounting.
Inspected opt-in guards/actual consumer/local-only model load and independently exercised
hash registration-order/scalar-bf16/frozen-parameter/RNG/gradient properties with synthetic
tensors. CLI hashes actual source bytes; library checks supplied provenance/accounting.
No claim about arbitrary library callers or executed paired LoRA initialization. No smoke,
tokenization/accounting, model/data score, remote call, scientific-result or frozen-header
edit by reviewer. Receipt hashes and caveats are in the review. Saved resource evidence
still fails memory admission; no process/job/flush or new monitoring.

Disposition: bounded engineering deliverable and required review complete. Actual7B/bf16/
PEFT/platform integration, paired-run enforcement, precision decision and complete finite
resource/peak/retry admission remain before separately authorized measured use. No automatic
7B/SFT/W/validation release. Parent resumes as sole writer after review commit. Final scoped
checks PASS: offline `make check` (Ruff278files;50prompt-path/trainer/pilot/strengthen/
repository/config tests), CPU7.01seconds; extra independent verification CPU0.97seconds.
Saved resource snapshot matches the method and fails both memory thresholds, without a
remote re-probe. Review work comfortably within additional60/original300CPU seconds.
`git diff --check` clean. Only review/STATUS/batch records and stale EXP-036 Next wording
changed, no source/header/config/Results edits. Conventional review-completion commit follows.

## 2026-11-04: explicit flush and training-start instruction

Owner explicitly requests the documented Claude-era guarded flush, then says to continue and
start training. Adopt that operational authorization: one unchanged guarded flush now, with
durable intent/outcome receipts and pre/post checks; no other-user process/container changes.
Initial checkout clean at `50373eb`. Then prepare/freeze the real7B/LoRA numerical smoke and
finite launch scope, retain required pre-use review, and start authorized training only when
its gates pass. The explicit start instruction supersedes the earlier blanket no-training
scope, but does not silently change W/C/recipe/precision rules or waive fresh numerical
integration, resource admission and pre-registration. No model/test score may precede its
committed/reviewed rule. Full caches remain adopted. Record unresolved precision policy
prospectively before any decisive score, not after seeing a preferred effect.

Guarded flush completed successfully once, `2026-11-04T09-28-46Z-17d90b40`, via unchanged
`run_spark_sft.py --spark dgx-spark-b flush --for train`. Intent/outcome receipts under
`artifacts/prompt-path-readiness-20261104/receipts`. MemAvailable rose34.48→67.70GiB, post-check
67.70; other container count3and GPU process count1unchanged, health200before/after, no problems.
No other process stopped. Readiness passes both existing memory thresholds at that snapshot.
Reserve EXP-037 before preparing its15step paired real7B/LoRA smoke: seed1000outside primary,
open then blocked, same full244step schedule prefix, one attempt/condition, no W/extraction/
capability or scientific selection. Proposed finite envelope: ≤2elapsed hours per job and
≤4.5Spark hours total including staging/admission/fetch, ≤5GBnew remote artifacts, no downloads
or environment changes. Fresh Sol/high pre-use gate before the new numerical wrapper/use.

EXP-037 concrete packet prepared: separate smoke-only graph/config with excluded seed1000,
dedicated fixed-prefix script, pinned-image/offline launch with hard wall/owned-container
cleanup, exact prefix/pair/host/remaining-resource admission helpers. Both base shard content
hashes and trainer package-freeze identity are checked before7Bloading. A new four-layer MHA
CUDA/BF16 sentinel exercises sliding/full branches before the open prefix; its outputs remain
unread, no local native-model rerun. Existing CPU smoke receipt/source version retained.
New guarded training stops nonfinite loss before backward and nonfinite gradients before
updates; synthetic tests verify parameters stay unchanged on failure. Primary CLI rejects
smoke-only configs. No real7B/CUDA call, test score, new image/download or process stop yet.

ADR-0041 is proposed only, with a pending owner clarification question about fixed8pair
precision risk/full ceilings; no implicit adoption from the separate start instruction.
Engineering EXP-037 does not depend on that answer. Pre-use review is one fresh OpenAI
Sol/high numerical/engineering gate, not another Astra/full direction assessment. Parent
commits this concrete code/config/procedure and pauses writes during reviewer ownership.

## 2026-11-04: fresh EXP-037 pre-use gate checkpoint

Fresh OpenAI Codex reviewer, requested Sol/high (backend not independently attested), reviewed
exact range `50373eb583b23024eb9457cecad7b106419e6edf..16b1b572e4bc20a1783f69d9194f7e3d133e8313`;
[distinct record](2026-11-04-review-prompt-path-7b-preuse.md). Clean initial checkout, parent
paused writes; no inherited worker context/personal memory/delegation. Shared-provider/family
limits disclosed. **FIX-BEFORE-USE for EXP-037 only:** post-timeout Docker inspect/kill lack a
shared hard cleanup deadline; monitor admission accepts an entire119minute run with one early
sample. Independent fake-shell/synthetic-metadata probes reproduce both without Docker/model
work. No mask/scientific-design defect identified; previous design/EXP-036 reviews retained.

Offline scoped `make check` PASS: Ruff282files and all69prompt-path/7B/trainer/pilot/strengthen/
config/repository tests; timed CPU7.25seconds. Additional probes CPU0.27seconds, under300CPU
seconds including source reads. Independently verified local base-shard cache identifiers,
r128parameter-count arithmetic and unchanged prefix/full-schedule constraints. No native model,
forward/GPU, smoke, score, data-content output, remote/network/deployment/download or scientific
edit. Only review/STATUS/batch records changed; no pre-existing edits preserved.

Disposition: parent resumes one-writer repair, commits tested source and requests changed-risk
re-review in this same fresh context before staging/first actual-stack attempt. No new full
review/Astra or repeated owner training permission. ADR-0041 remains proposed/pending separately;
no primary eight-pair/W/capability/validation release. No model output has been seen. Final
documentation checks/commit follow; no automatic reviewer launch or execution.

## 2026-11-04: EXP-037 pre-use engineering repairs

Parent resumed clean at `b6f7ab3271deb8c6dcbbb9ce59ca9e0055b8f834`, sole writer. Added a
stdlib-only staged-host controller with one monotonic deadline across job, termination grace
and every Docker inspection/kill/absence query; each client runs in its own process group,
including descendants holding stdout pipes. A non-trainer is never killed; cleanup uncertainty
returns3and stops subsequent launches. The parent end/exit-code recorder remains intact.
Configured existing host Python explicitly, no dependency installation/environment changes.
Added strict start/end/time/cadence coverage with prospective30second scheduling slack on the
60second monitor. Missing119minute history, internal gap, tail loss, late first sample,
duplicate/backward/malformed times and missing snapshot time reject admission. Stalled
ps/inspect/kill adversarial tests exercise actual elapsed deadlines, not timeout stubs.

No model/remote call, data output or attempt; EXP-037 header/rules/Results remain frozen with
an explicit prospective engineering correction below Results. Owner ADR-0041 item still
unanswered. Required same-context targeted re-review follows committed repair; no new full
review or permission request. Scoped verification and commit recorded below.

Offline scoped `make check` PASS: Ruff284files and80prompt-path/7B/trainer/pilot/strengthen/
config/repository tests, including actual subprocess deadline controls and full monitor
coverage failures. `git diff --check` clean. Commit repairs, then parent pauses writes for
same-context changed-risk review; no fresh model reviewer or repeated direction assessment.

## 2026-11-04: EXP-037 reviewed-source staging boundary

Parent resumed clean at `d755084151b7d0973b73dc41958f258f83200ace`. Same independent reviewer
cleared source `cba4c48526a6e0caa6f1e0c4b3ce027aea2e65c4` for the exact engineering scope;
both operational defects closed. A read-only machine query at10:50:48Z confirms driver,
DGX OS, kernel and trainer/eval image pins. Set the permitted README source-hash line before
launch. Next: write-once overall clock before staging, selected free arm/A1/code only,
configured host-interpreter check, fresh S3/manifest/reservation and open prefix. One attempt
per condition, no model output seen yet. ADR-0041 still pending independently. Documentation
verification/commit precede staging; no inference or primary scientific training is implied.

Final documentation checks PASS: offline `make check` (Ruff282files,14repository/config tests)
and `git diff --check`. Conventional docs-only checkpoint commit follows; repair is the next
authorized task, not an owner decision or scientific result.

## 2026-11-04: EXP-037 targeted repair gate passes

Same fresh independent OpenAI Codex Sol/high reviewer context resumed for exact range
`b6f7ab3271deb8c6dcbbb9ce59ca9e0055b8f834..cba4c48526a6e0caa6f1e0c4b3ce027aea2e65c4`;
[review addendum](2026-11-04-review-prompt-path-7b-preuse.md#targeted-repair-re-review--2026-11-04).
Clean initial checkout, parent paused. **PASS atcba4c48 for the exact EXP-037 sentinel and
paired15step7B/r128 engineering attempt scope.** Shared monotonic deadline bounds process
grace/Docker cleanup with fail-closed uncertainty; full timestamp/cadence/start-tail coverage
closes the119minute single-sample counterexample. Both earlier findings resolved; no changed
scientific rule/full-review trigger or new reviewer/Astra. Shared-provider/family limits remain.

Independently inspected stdlib controller/host wiring and probed TERM-resistant descendants,
preserved primary exit status, still-present-container rejection and monitor boundary cases.
Offline scoped `make check` PASS (Ruff284files,80tests), CPU7.51seconds; extra probes CPU0.44seconds
total, under additional60CPU seconds with source reads. No native model/GPU/forward/score,
tokenization/data-content, remote/network/deployment/download or attempt. Parent resumes after
docs-only review commit as sole writer: record repaired source hash and write-once overall
clock before staging, enforce current resource/manifest/host/pair gates, execute authorized
engineering family once, preserve failure/stop. Recorded evidence review precedes consequential
use. ADR-0041 remains proposed/pending; no primary8pair/W/capability/validation release or repeated
training-start permission. Final record checks/commit follow; no pre-existing edits preserved.

Final record checks PASS: offline `make check` (Ruff284files,14repository/config tests) and
`git diff --check`. Conventional docs-only PASS commit follows; parent then resumes checkout.

## 2026-11-04: EXP-037 open training started

Code/input staging completed from reviewed source `cba4c48526a6e0caa6f1e0c4b3ce027aea2e65c4`.
Write-once overall clock precedes staging, start10:52:02.148251Z, total deadline15:22:02Z.
Receipt `results/receipts/overall-clock-v1.json` in EXP-037 is the durable source. Selected
free arm/A1 remote hashes match; configured host interpreter imports the stdlib controller
without installation; staged code/archive/selected-input bytes and two-job output reserve
pass finite headroom (`open-resource-admission-v1.json`). No download, image/environment
change or new flush. Existing successful flush remains the sole first-boundary attempt.

Fresh S3 passes and the unchanged reservation/manifest wrapper starts
`prompt-path-open-seed1000-exp037` at10:53Z; code hash in README set before staging. See
`open-launch-v1.json`, `s3-prompt-path-open-seed1000-exp037.json` and matching manifest under
EXP-037/results/receipts. First progress observation confirms one named container running,
without a published exit code. This is actual authorized engineering training, with the
CUDA/BF16 sentinel before7Bloading, not the primary eight-pair scientific family. No W,
capability, validation, probe or extraction call. Both15step results remain unknown.

Continue with read-only `run_spark_sft.py --spark dgx-spark-b progress --run
prompt-path-open-seed1000-exp037` and non-replacing `sr.poll_script` incident checks. On exit,
fetch to `artifacts/EXP-037/attempts/open`, require `prompt_path_7b.check_attempt`, exact recorded
command/source/image/platform, current time/byte headroom and fresh S3 before the one blocked
attempt. A failed/unknown cleanup, monitor/memory/OOM/comparability incident or finite cap stops
the family. No retry/repair-and-resume. Record an interrupted monitoring handoff, never assume
completion. ADR-0041 owner question remains unanswered, independently of this smoke.

First optimizer step confirmed at11:00:59Z, finite loss/gradient, unchanged warmup step1LR0;
streamed engineering receipt `open-first-step-v1.json` preserves quantities and non-replacing
host poll. This is one excluded-seed progress observation, not complete smoke/pair admission
or a causal effect; no CI/test-set claim applies. Current per-step timing resembles the
historical estimate, not a blocked throughput certification. Host monitor/OOM checks pass at
this observation; both final condition reports remain pending. Native code is unchanged.

Checkpoint disposition: running open job, automatic15step completion/job hard deadline and
one-minute recording on remote host; no automatic blocked/primary coordinator. Continue
authorized monitoring/fetch/admission without asking for training permission again. Main
precision/full-envelope choice remains a distinct pending owner item. Launch and first-step
records self-checked with scoped offline `make check` (Ruff284files,14config/repository tests),
`git diff --check`; final progress-record commit leaves a clean checkout and running job.

## 2026-11-04: owner adopts ADR-0041 option 1

Parent resumed clean at `d3e8abcebd4ef192cbf6930e9e30ab1b36efa75a`, sole writer. Owner chat
(translated): "I agree with recommendation 1 from TODO." The unique open item is ADR-0041;
record option 1 and its exact adoption in TODO/ADR, update method/plan prospectively before
any new-arm W score. Fixed eight paired seeds, unknown power, mandatory final precision
stop/no extra seeds; accepted complete time/storage/retry ceilings are in ADR-0041. This
closes the owner item and authorizes the gated decisive build/review/training chain without
another owner release. Owner-choice recording itself needs no independent review; the new
concrete decisive procedure/integration still requires one fresh OpenAI Sol/high gate.
Prior direction/EXP-036/037 reviews retain unchanged coverage; no routine Astra call.

Reserve EXP-038 in REGISTRY first, then create its explicit registration draft. No primary
model, W score, probe/capability/validation/inference is run. Concrete runtime/analysis
configs, paired numerical inference/branch tests, unscored nuisance pre-flight and cumulative
resource/pair admission remain build tasks; this draft is not frozen or launchable. Accepting
precision risk is not evidence that eight pairs achieve informative precision. Historical
W/orientation/C/recipes/Results unchanged; all-layer/both-position new caches retained.

## 2026-11-04: EXP-037 open admitted and blocked started

Non-replacing poll finds open exited 0 with no container/wrapper, no OOM and all 15 steps.
Fetch hash-verified artifacts to `artifacts/EXP-037/attempts/open`. Package `check_attempt`
passes full prefix/graph/init/exposure/platform/runtime/monitor timestamp-cadence coverage;
fetched manifest equals original receipt and exact rebuilt command. Engineering source of
truth: EXP-037 `results/open-admission-v1.json`; no W/test-set/effect estimate. No final or
intermediate adapter, evaluation or capability input was produced by this prefix.

Before the one blocked attempt, compare current machine/image pins to admitted open,
recheck staged source/template hashes and measure owned staging+open-output bytes. Remaining
worst-case time/output headroom passes. Fresh S3 passes with no flush needed; the existing
guard permits no gratuitous flush when S3 passes. Launch
`prompt-path-blocked-seed1000-exp037` at12:09Z from the same reviewed `cba4c48` source. See
write-once blocked resource/manifest/S3/launch receipts in EXP-037. Fixed overall deadline
15:22:02Z and 7200+60-second job cap remain; no retry or threshold alteration. Monitor/fetch
blocked and require complete exact-pair admission before consequential use or declaring
EXP-037 pass. Changes/checks/final commit follow; no unrelated edits preserved.

Owner additionally instructs (translated): "Continue the experiment without my permissions.
Do not forget to use flush if free RAM on the Spark is insufficient." Continue autonomously
within ADR-0041 and the registered gates; no repeated launch/flush permission questions.
Use the unchanged guarded flush at most once per job boundary only for an S3 memory-only
failure, with durable intent/outcome and verified post-check/service health. Unverified
flush or any other registered failure remains a finite stop, not permission for repeated
flushes, other-user process changes, threshold relaxation or a substitute experiment.

Blocked's first finite optimizer step is confirmed, with matching open first-step target/
input counts; `blocked-first-step-v1.json` is progress only, complete pair admission pending.
No new flush required at this boundary. Scoped offline `make check` PASS: Ruff 285 files,
61 graph/7B/config/repository tests. Editorial/receipt completion checked with config/repo
tests and `git diff --check` before the adoption/progress commit. Parent continues the
authorized concrete EXP-038 build while the bounded blocked prefix runs; no new owner item.

## 2026-11-04: EXP-037 completed; concrete EXP-038 build/freeze

Primary OpenAI Codex worker, requested Sol/high role, resumed the accepted direction from
`a307ab2` with no pre-existing edits. Owner again explicitly directs continuation without
permissions and guarded flush if Spark RAM is insufficient. Continue the whole finite
registered chain after its gates; no repeated owner release or routine Astra review.

EXP-037's second prefix exits 0. Hash-verified fetch plus package admission checks both
full prefixes and manifests/commands, identical initial LoRA/packed/LR/target/runtime/host
identities and byte-identical complete accounting. Final time/owned-byte admission passes;
source of truth is `EXP-037/results/smoke-admission-v1.json` and its final resource receipt.
Only the original first-boundary flush was needed; no second flush, retry, data/model
download, new image or environment change. No new-arm W/capability score, neural extraction
or locked validation. Engineering PASS is not an effect/precision or full-dose certificate.

Built the separate EXP-038 strict study config, full-budget producer/admission, fixed
counterbalanced 67-job plan, durable locked coordinator, finite host/CLI/local process-group
deadlines, current platform/input/resource admission and existing guarded-flush integration.
Submission/flush intents precede actions; unknown outcomes do not create new submissions.
No automatic failed-model retry/reset; the one global infrastructure allowance stays bounded
and requires inspection. Resource/transport/fetch windows are finite. Scalar/full-ledger and
paired checks precede the next seed. Final adapters only are fetched; quarter adapters stay
remote. W/orientation/C and both historical recipe files/Results remain untouched.

Important pre-use repair during self-check: the overall accounting digest includes package
versions and differs between Mac and pinned Spark even when packed rows/steps are identical.
Pin packed SHA and the entire canonical step-ledger SHA (verified against saved historical
seed 0); validate runtime freeze separately. No changed targets, optimization or permissive
"approximately equal" matching. This was found before any main run, not after a model score.

Paired inference reuses P2.3 with one within-seed-difference variance component and shared
source-stratified item draws, not independent arms. Bind actual draw indices and pair IDs;
test covariance cancellation, analytic paired-t/Normal limits, missing/misaligned identities,
all material/bounded/inconclusive/technical/capability/precision branches. Apply the method's
negative-open prerequisite before all mechanistic readings; closed 95% bounds and fixed
precision stopping, no 90% TOST substitution or interpretation of failed positivity as absence.

The independently gated local consumer uses existing full extraction/identity loaders,
normal open attention and unchanged L0 fits. Exact old-base array reproduction precedes any
new checkpoint score. New W-only aggregation reuses the existing tie/orientation/source
weights without the deferred d_null/beta inference. CV/final convergence warnings stop;
no changed iteration cap/C grid. Preserve full caches, every score/readout array and all
descriptive companions; local group deadline covers extraction descendants. The coordinator
finishes for independent result review, not another experiment. A partial/failure result is
never silently overwritten or re-run until passing.

Unscored pre-flight uses the existing package/seed on spent C metadata/length only; no model
or readout. Read-only NPZ-header census confirms existing full base fit/C float16/uncompressed
layout, alongside measured adapter/free-disk sizes in EXP-038 resource pre-flight. Actual
new writer identity/shape/peak and conservative inventory admission remain mandatory.
Pre-use review is allowed to reproduce only the already-known old base using cached L16
states and fixed old L0/W procedures (bounded verification, no new adapter fit/model/forward).
This independently checks real baseline numerics/convergence before committing hundreds of
machine hours; no new-arm W is available or permitted before its gate.

Self-checks: scoped offline `make check` passed Ruff 298 files and 229 graph/statistics/
training/orchestration/config/repository tests before final record completion. Actual
end-to-end local consumer tests use invented two-pair data/stub readouts and exercise all
32 extraction slots, exact-reference stop before any adapter fit and write-once reports;
no actual model/cache extraction/fit. Fake CLI/Docker process groups test bounded cleanup,
unknown submission durability, unverified flush blocking and owned-only incident termination.
Final documentation/receipts checks and commit precede the fresh gate. Parent then pauses
all checkout writes; reviewer gets exact range and repository evidence, not worker context.

## 2026-11-04: EXP-038 combined pre-use gate requires operational repairs

Fresh OpenAI Codex reviewer, requested Sol/high (backend not independently attested), reviewed
exact range `a307ab2..9f50878a5619e6f135a124e52dd0b0d231e87818`; [distinct record](2026-11-04-review-exp038-preuse.md).
Initial checkout clean, parent paused; no personal memory, worker conversation or delegation.
Shared-provider/possible-family limits disclosed. **FIX-BEFORE-USE for the whole study:**
trainer-only host cleanup refuses remaining owned capability containers with role eval;
final job completion can bypass actual200GBremote inventory admission. Independent actual-
controller/final-consumer synthetic probes reproduce both. No PASS receipt; no primary staging,
training/extraction/new-arm score or source/scientific repair by reviewer.

Exact old-base L0/W reproduction PASS for all reference IDs/scores/direction/bias/C/1,000draws;
all21CV/final fits converge (max127/1,000iterations). Independently reproduced EXP-037 saved
pair/command/launch/accounting admission and1,134finite branch cases. Offline scoped make check
PASS: Ruff298files/75tests, CPU4.97seconds; baseline timedCPU14.57seconds; other independent
probesCPU1.24seconds. Total with reads/final records comfortably under600CPU seconds.
Full review not due: unchanged identification already reviewed; concrete decisive policy/
integration covered here. No new owner action, Astra/direction repeat or review-of-review.

Disposition: parent resumes one-writer versioned repair of the two findings, then same-context
changed-risk review before any whole-source PASS/staging/use. Keep fixed rules/results/inputs
and finite owner envelope; no repeated training release. Final record checks/commit follow;
reviewer changes only review/STATUS/batch records and hands back a clean checkout.

Final records-only offline make check PASS: Ruff298files/14config/repository tests,
CPU.80seconds; git diff --check clean. Conventional review-record commit follows; parent
then owns the checkout for the scoped repairs. No pre-existing edits preserved.

## 2026-11-04: parent repairs the two EXP-038 pre-use blockers

OpenAI Codex primary, requested Sol/high, resumes sole checkout writer after8fa8b53;
initial tree clean. Owner explicitly directs autonomous continuation and guarded flush when
Spark RAM is insufficient; no repeated release is required. No main staging/model/score.

Version the two operational fixes prospectively (EXP-038 post-header addendum): closed expected
trainer/eval role propagated through supervisor/CLI and exact-role fallback stop; ended/live
or unknown container cannot enter fetch/admission, wrong-role/unverified cleanup remains a
pending stop. Preserve default EXP-037 trainer command bytes and all old receipts/results.
Actual fake-Docker tests exercise eval timeout kill, foreign-role refusal, absence certification,
shared stalled-query deadlines and actual coordinator pending termination.

Add a pure actual cumulative-resource audit and integrated fresh post-fetch/pre-publication,
all-done and pre-analysis gates for400Spark/64local hours,133GBlocal writes/20GBfree reserve,
200GBremote bytes. Charge admission/inventory elapsed overhead even when it fails; never
publish an invalid admitted identity. Actual final-capability tests cover every ceiling,
unreadable inventories, successful repeated audits and no analysis after failure. Preserve
all artifacts/charges and finite sticky stops; no automatic retry/reset or scientific rule change.

Checks: scoped offline make check PASS, Ruff299files and222tests (new cleanup/runner/training/
study plus existing inference/analysis/7B/config/repository/Spark/coordinator coverage).
Initial synthetic run exposed two test-fixture issues: first Docker process could exhaust a
.3s allowance before writing its log; Spark test consumed the budget before fetching instead
of during admission. Corrected fixture timing/injection, no relaxed production deadlines.
Final focused runner/checks and diff verification precede commit/handoff. Config digest and
registered endpoints/rules remain unchanged. Same reviewer context checks changed risks and
may issue whole-source receipt only if all gates pass; parent pauses writes during that review.
Disposition: review, then stage/initialize/run the reviewed finite chain without owner action.

Final focused offline make check PASS: Ruff299files/32runner-config-repository tests after
charging pre-analysis inventory time locally; git diff --check clean. Commit below is the
reviewed-source candidate; parent hands checkout ownership to the same reviewer context.

## 2026-11-04: EXP-038 changed-risk gate passes

Same fresh independent OpenAI Codex Sol/high reviewer context resumes clean for exact range
`8fa8b53da2969eb516f1a20e24812e4baa11fb18..4a2d6ba38430bdb318c99e8dad747489dc4a6323`;
[review addendum](2026-11-04-review-exp038-preuse.md#targeted-repair-re-review--2026-11-04).
**Whole-source PASS at4a2d6ba** combines the original numerical/training/engineering gate with
the changed-risk checks. Expected-role eval/trainer cleanup and failed/live-container stops
close finding1; actual post-completion/all-done/pre-analysis resource admission closes finding2.
Independent original counterexamples now stop/clean correctly; deterministic-clock probes
verify admission/query, pending-step and standalone pre-analysis local charges at the ceilings.
EXP-037 exact command/launch/accounting reconstruction remains unchanged. Baseline reproduction
and previous numerical/design coverage retained; no repeated old-base fit or new model/score.

Config-bound PASS receipt `EXP-038/results/preuse-review-v1.json` names full4a2d6ba source and
allows the fixed local consumer. Offline scoped make check PASS: Ruff299files/111tests,
CPU4.30seconds; additional probes about1.45CPU seconds. Total reviewer compute remains below
the original600CPU-second allowance. Shared-provider/family limits and unknown power remain;
no new full/Astra review trigger, delegation or owner decision. No source/scientific repair
by reviewer and no main staging/training/extraction/new-arm score.

Disposition: parent resumes one-writer ownership after records-only commit, fills permitted
source hash, stages/times exact reviewed archive and pinned inputs, initializes once, and runs
the finite chain with current gates. No renewed training/flush release; unknown outcomes stay
durable, no repeat-until-pass or successor. Independent result review follows fixed analysis.
Final record checks/commit follow; checkout handed back clean, with no pre-existing edits.

Final records/receipt checks PASS: offline make check, Ruff299files/14config-repository tests,
CPU.70seconds; exact receipt source/config binding and git diff --check verified. Conventional
records-only PASS commit follows; parent then resumes the checkout without a new review.

## 2026-11-04: EXP-038 staged and first full training launched

OpenAI Codex primary, requested Sol/high, resumes sole writer after clean reviewer handback
c8fe3fc. Whole-source PASS receipt binds4a2d6ba38430bdb318c99e8dad747489dc4a6323 and unchanged
study config, including allow_analysis:true. Source hash filled/committed in fa9b07b before
promotion. No new owner release/reviewer, scientific changes, paid compute or downloads.

Operator scratch invokes existing reviewed stage/stage-capability/initialize CLI only,
bounded process group with file logging and a durable exclusive promotion intent. Stage only
reviewed archive, free arm, A1 and existing capability inputs; all175local capability files
verified/restored, including the held-out NLL removed by historical cleanup. Measured promotion
charge and exact review digest: EXP-038 `results/staging-and-initialization-v1.json`. Full
EXP-037 wall charge, staging and conservative1hpre-use local charge retained in exclusive
coordinator ledger; no resource history reset. Named promotion logs remain in artifacts.

First foreground reviewed coordinator step passes live S3/machine/images/inventory/family
headroom and launches `open-seed0-exp038`; manifest/S3 receipts in EXP-038 `results/receipts/`.
It is a complete244update training, not another prefix smoke. Live S3 passes with43.9GiB
available against40GiB; no flush attempted because no RAM-only failure. Subsequent boundaries
retain automatic once-per-boundary guarded flush and service/other-user verification.

Start exactly one detached `coordinate_prompt_path.py run` under caffeinate; exclusive intent,
PID/command receipt and coordinator.log under `artifacts/EXP-038/`. Coordinator lock prevents
concurrent actions; source/config snapshots remain enforced while editorial/results commits
are allowed. Background deterministic monitoring/submission does not consume agent sessions.
It continues16trainings/51capability jobs then full-cache extraction/fixed analysis, under all
registered gates, and ends for fresh result review. No automatic scientific successor.

Read-only live operator observation confirms wrapper/container running, exact model weight
loading completed and two regular memory samples without kernel OOM increase; saved timestamped
observation in artifacts. No final adapter/capability decision/new-arm W yet. These are technical
launch observations only, no scientific estimate/CI. Monitor full-dose timing/held-out curves
and all resource/comparability gates; the prefix did not guarantee their success.

Next: supervise existing loop/ledger (do not initialize/start another), preserve all artifacts
and runtime source. On sticky failure inspect the existing attempt; no reset/retry-until-pass.
At registered completion obtain fresh independent result review before any next experiment.
STATUS/REGISTRY/README running state aligned; final scoped checks/commit follow. Disposition:
continue, no owner action; whole experimental batch remains incomplete while the chain runs.

Final offline make check PASS: Ruff299files/14config-repository consistency tests; diff check
clean. Live read-only follow-up at14:43UTC confirms four monitor samples, container/wrapper
up, kernel OOM unchanged and the registered step0held-out evaluation completed before updates.
The gradient-checkpointing cache warning is the existing Transformers automatic use_cache=False
path, not a changed recipe. Deterministic coordinator heartbeat continues in saved observations.

First optimizer step1/244 independently observed at14:46:51UTC: live wrapper/container,
eight monitor samples, unchanged kernel OOM, finite logged loss/gradient; initial zero LR
matches frozen warmup. Technical-only receipt `EXP-038/results/execution-start-v1.json`
binds the saved observation SHA. No full-dose timing/comparability, capability/W/precision
conclusion follows. Source/config verify unchanged, one attempt/no stop, loop heartbeat live.
Finish with clean committed records; running batch is not marked done.

## 2026-11-05: status inspection finds a numeric-redaction monitor stop

OpenAI Codex primary requested Sol/high; initial tree clean at9293076. STATUS/batch/ledger
read first. Owner asks status within the standing autonomous direction; no new release needed.
At2026-11-04T20:41:46UTC the saved poll has a redaction marker inside last_sample. parse_poll
raises ValueError and the local loop stops with generic source/resource/admission uncertainty.
No producer failure, termination, new attempt or resubmission. Source/config originally exact.
Read-only live observation at20:57:39UTC confirms the original container/wrapper running,
step93/244, complete cumulative RAM/OOM counters above the registered floor, no OOM increase.
Training/held-out curves are technical monitoring only, not an effect/W/capability decision.
Saved observation operator-observation-20261104T205739Z.json; original incident
observations/open-seed0-exp038/20261104T204146530671Z.txt, under EXP-038 artifacts.

Bounded repair: one closed numeric status consumer reads exactly once and validates internally
before redacting presentation, without emitting raw replies or rereading away adverse evidence.
A narrowly gated one-time resume binds exact review/config/incident SHA and old/new source.
Only the local transport/monitor files may change; compare the complete original runtime
contract and preserve every scientific producer/consumer/config. Keep archived producer4a2d6ba,
all attempt identities, launch clocks and resource history. Fresh cumulative min RAM/OOM/sample
identity and unchanged incident policy must admit the same single active job. Fresh resource
audit and conservative.5hlocal repair-work charge precede clearing the inspected stop; persist
an append-only resume/source/review record. No model retry, new archive, generic reset or
successor. Saved incident remains immutable. One writer; same independent reviewer checks
changed risks only (<=300CPU seconds, synthetic/local saved evidence, no new model/score).
Parent self-checks single-observation adverse/malformed/secret protocols and exact resume or
refusal paths, then commits and pauses writes before review. Full/Astra repeat not due.

Parent scoped offline make check PASS: Ruff300files; all selected poll/runner/Spark/transport/
coordinator/config/repository tests pass. Incident technical receipt is committed separately
from immutable original artifacts; no score reread or model operation. Final receipt check
and commit precede same-context changed-risk review; parent then pauses all checkout writes.

## 2026-11-05: targeted monitor review requires numeric-domain repair

Same independent OpenAI Codex reviewer context, requested Sol/high, reviewed exact range
`9293076..66ff1160d6e71b5f409406d772e3e7d10719059d`; [distinct incident review](2026-11-05-review-exp038-monitor-repair.md).
Clean initial checkout; parent paused, records-only reviewer ownership. **FIX-BEFORE-RESUME:**
closed numeric syntax still calls legacy float-to-int parsing without field/domain checks.
Independent actual SparkAccess counterexamples turn fractional OOM/container states, negative
sample counts, missing cumulative RAM minimum and oversized/future sample time into wait.
No PASS receipt. Original scientific/pre-use PASS and producer4a2d6ba remain unchanged.

Saved incident SHA matches. Independent scratch clone of the full actual ledger/source contract,
real git reads and synthetic transport/resources verifies valid one-time resume preserves every
producer/attempt field and charges; eight forbidden-stop/source/adverse/identity cases reject.
Single-read/redacted-output handling and exact four-file monitor-only source boundary pass
their stated checks; semantic malformed status remains the blocker. No remote/model/score,
running job operation, source repair, delegation, generic reset or owner decision by reviewer.

Scoped offline make check PASS: Ruff300files/216tests, CPU3.79seconds; independent real-git
scratch-ledger probeCPU31.39seconds plus subsecond semantic counterexamples. Total comfortably
under300CPU seconds. Parent resumes one-writer protocol repair after review-record commit,
versions/tests and requests same-context changed-risk check. No full/Astra repeat or new owner
release. Final record checks/commit follow; preserve original incident and every spent charge.

Final records-only offline make check PASS: Ruff300files/14config-repository tests and
git diff --check. Conventional records-only review commit hands back a clean checkout;
no monitor-resume receipt/source/config/producer or immutable incident was modified.

## 2026-11-05: exact poll-domain repair before monitor use

Parent resumes sole writer after763b455 (clean). Targeted reviewer found legacy float
truncation/domain permissiveness in the new wrapper before any use; no resume receipt/use.
Replace the legacy conversion in poll_once with exact Decimal-to-integer validation, bounded
nonnegative signed64wire values, closed presence/container/exit domains, coherent positive-
sample RAM/timestamp/OOM requirements and last_sample<=now. Integral AWK byte notation stays
supported; zero-sample startup and completed/optional fields retain legitimate semantics.
No private raw output or adverse reread, producer/recipe/config change, model restart or
new attempt. Version and same-context re-review this protocol-only fix; original scientific
PASS and passed one-time resume safeguards remain in force. Tests exercise all five exact
reviewer counterexamples plus fractional/negative/domain/coherence/large-exact/startup/end
cases through actual SparkAccess. Parent paused writes after commit handoff below.

Final scoped offline make check PASS (Ruff300files and all selected protocol/runner/Spark-
command/config/repository tests); diff check clean. Same-context changed-risk handoff follows.

## 2026-11-05: exact monitor protocol and one-time resume gate passes

Same independent OpenAI Codex Sol/high reviewer context reviews clean exact range
`763b4557fdd664042243170f228ad2607400bd55..ce477842d9be4f5bb5a6e1e27270ed2f3024b567`;
[targeted addendum](2026-11-05-review-exp038-monitor-repair.md#exact-protocol-changed-risk-re-review--2026-11-05).
**PASS atce47784 for the local monitor repair/one-time resume.** Exact Decimal conversion,
bounded integer domains and coherent cumulative evidence close the malformed-status finding.
Independent48-case matrix rejects every fractional/negative/overflow/huge-exponent input after
one read; integral AWK notation/large integers remain exact. Real-git/scratch-ledger valid
resume preserves producer4a2d6ba/every attempt, verifies the exact four-file source boundary,
adds.5local-hour charge plus checks and appends history. No real ledger/job/score operation.

Receipt `EXP-038/results/monitor-repair-review-v1.json` binds exactce47784source, original
producer/config/incident SHA/run, four runtime paths and repair charge. Previous refused-stop/
source/adverse safeguards and original scientific PASS retained; no full/Astra repeat or
owner action. Scoped offline make check PASS: Ruff300files/92tests, CPU2.02seconds; extra
independent probesCPU6.40seconds, total original plus continuation under300CPU seconds.

Disposition: parent resumes sole writer after records-only commit, uses the gated resume once
and continues only on fresh cumulative evidence/resources. Preserve sticky failure/unknown
outcomes, all artifacts/charges and original producer; no restart/retry/reset/new archive or
successor. Independent result review remains due after the registered finite chain. Final
record/receipt checks and commit follow; checkout handed back clean.

Final records/receipt offline make check PASS: Ruff300files/14config-repository tests;
source/config/four-path receipt binding and git diff --check verified. Records-only PASS
commit follows; parent resumes checkout ownership without another owner/reviewer release.

## 2026-11-05: reviewed monitor restored; original producer continues

Parent resumes sole writer after clean c01e955 handback. Exact targeted PASS for monitor
ce477842d9be4f5bb5a6e1e27270ed2f3024b567 binds original producer4a2d6ba, config, incident,
four local runtime paths and.5hconservative repair charge. Same-context review confirms all
five original/48additional malformed counterexamples rejected once, exact integral notation
and real-git/scratch-ledger resume; original scientific/numerical/training PASS unchanged.

Invoke gated resume-monitoring CLI once with exact review/incident. Actual fresh cumulative
min RAM/OOM/sample/freshness and measured resource audit pass, source contract matches; append
resume record and clear only inspected stop at2026-11-04T21:16:34UTC. Same producer archive,
single attempt/launch clock and all spent charges preserved. No model restart/new submission.
Recovery technical receipt in EXP-038 `results/monitor-resume-v1.json`; private runtime state
and exact observations stay in artifacts. No flush attempted during the active training.

Old local coordinator PID absent; start exactly one detached reviewed coordinator-v2 under
caffeinate with exclusive v2intent/PID receipt and `coordinator-v2.log`. Fresh saved observation
confirms renewed heartbeat, live producer step98/244, finite logged loss/gradient and no
kernel OOM increase. This is technical progress, not W/capability/effect evidence. Retain all
full caches when later reached and automatic guarded flush at eligible job boundaries.

Next: existing finite loop, no duplicate/reset; final independent result review after fixed
chain/analysis, or inspect finite technical stop. STATUS/REGISTRY aligned; final checks/commit
follow. Disposition continue, no owner action; experiment remains running, not done.

## 2026-11-05: reachability-stop operational adjudication

Same OpenAI Codex reviewer context, requested Sol/high, reads clean76d511e and the saved ledger/
coordinator-v2 evidence; parent pauses checkout writes. [Narrow disposition](2026-11-05-review-exp038-reachability-stop.md).
Ledger is stopped beyond the1hour recovery window with pending owned cleanup for the original
single attempt. All297runtime-contract files remain exact. Parent reports restored access/
healthy technical progress, which does not waive the already triggered stop.

Reviewed source services pending_stop before fresh polling/reachability clearing. Synthetic
actual-step control-flow probe confirms that ordering without remote actions. Parent should
execute existing exact-role cleanup with grace/absence verification;20hour host cap is not a
wait-to-finish exception. Natural prior completion still leaves family stopped/no primary branch.
No remote/termination/retry/ledger/source/model/score action by reviewer; original scientific
and monitor PASS remain scoped, no full/Astra repeat/new owner question.

ADR-0041 already authorizes one infrastructure retry after inspection; no extra owner choice
or inherently new source change is required. Narrow record specifies verified cleanup/end/
technical infrastructure diagnosis independentW, preserved full charges/failed attempt, fresh
source/platform/S3/cumulative capacity, exclusive lock and append-only inspected transition
before one existing reviewed retry1launch. Unknown submission remains durable, no resubmission.
Actual prerequisites are not yet certified; current task is pending cleanup. No generic reset,
checkpoint resume, alternate seed/recipe or second retry. Final record checks/commit follow;
parent resumes sole writer for authorized cleanup and bounded eligibility inspection.

Final records-only offline make check PASS: Ruff300files/14config-repository tests and
git diff --check. Records-only disposition commit follows; clean ownership returns to parent
for pending cleanup, then concrete inspected-transition evidence/versioned record before use.

## 2026-11-05: outage cleanup and prospective single infrastructure retry

OpenAI Codex primary requested Sol/high; initial tree clean76d511e. User requests status under
standing autonomy. Local loop had stopped after SSH outage>1h with pending owned cleanup;
access restored, original producer still running. Independent operational disposition62c686c
requires pending cleanup, not a healthy-job exception. Parent runs existing locked step;
role-matched trainer stop/60sgrace/absence verification succeeds. Existing finish fetches
metadata only and records ended2026-11-05T05:03:07UTC, exit137, admittedFalse, pending cleared.
No final endpoint/W. Partial run214/244 is not a primary result; all remote checkpoints kept.
Exit137 follows our required stop, with start/end kernel OOM0; not an inferred OOM failure.

Saved outage/cleanup snapshots, full host monitor, launch and step streams bind the incident.
Monitor has complete coverage (all rows valid, max gap61s), finite per-step losses/gradients;
exact original command/supervisor and platform preserved. Partial attempt lacks final run/
accounting/initial-hash receipts, so is not admitted; original pinned source gates precede
model loading and final retry comparability still must be established. No W read/selection.
One initial scratch assertion compared snapshot strings to integer0; corrected conversion,
no remote mutation or change to protocol. No network/VPN setting changed; root cause below
SSH availability remains unknown, access is currently restored, future reliability unproven.

Existing owner-authorized singleinfra retry may be considered after inspection (no new owner
choice). Descriptive actual resource/source/S3/whole-history evidence is committed in
EXP-038 results/infra-retry-preflight-v1.json. Current measured capacity passes the unchanged
full remaining-family/storage limits, with original attempt and fetch overhead retained.
Prepare one exceptional existing Runner.launch under the same lock, exact independent review
and immutable evidence/operator SHA. Full operator source is versioned in
results/infra-retry-plan-v1.json, regenerated to system scratch only for execution after PASS.
No production code/config/source-contract change, old-attempt reset, checkpoint recovery or
second retry. Append previous stop/incident/review/resources before clearing only resolved
stop and immediately launching same open seed0retry1from base. One-shot marker precedes
launch; failed/refused launch stops, unknown durable submission is only polled, never resubmitted.
Producer4a2d6ba/monitorce47784/scientific PASS retained. Fresh normal S3/platform/capacity and
conditional guarded flush are executed again by reviewed launch. No retry launched yet.

Parent versions packet/checks and pauses checkout writes for same-context pre-use review of
this exact one-time operator/eligibility (<=180localCPU sec, no remote/model/W). No full/Astra
repeat; no further retry or replacement experiment after a new finite stop.

Pre-use packet checks PASS: scoped offline make check, Ruff300files/14config-repository tests,
diff check clean. Working scientific source remains exact; commit then reviewer sole writer.

## 2026-11-05: exact single-infrastructure-retry packet passes pre-use review

Same independent OpenAI Codex reviewer context, requested Sol/high, reviews clean exact packet
`54060dc6260949e84fb49bc12dcf641e87c07211`; [distinct gate](2026-11-05-review-exp038-single-infra-retry.md).
**PASS for only the exact one-shot operator/preflight and open seed0retry1**, bound by receipt
`EXP-038/results/infra-retry-review-v1.json`. No production source/config/contract change,
remote/model/score action, actual ledger transition or launch by reviewer; parent paused writes.

Independently reproduced all old metadata/cleanup/snapshot digests, exact original command/
supervisor/platform, complete863rowhost monitor,214finite step rows and22finite engineering
held-out monitor rows; partial correctly not admitted. Actual saved capacity reproduces exactly
with17.196544586spent/361.95remaining family hours. All297runtime files exact. Exact operator
on seven scratch-cloned real-ledger cases preserves old attempt/source/charges, persists one
intent before submission, stops on refusal, retains unknown intent and rejects reused/wrong/
changed-metadata/live-old states before launch. No second submission. Fresh gates remain binding;
future reachability not established and no second infrastructure retry is allowed.

Invocation requires PYTHONOPTIMIZE=0/plain uv Python (no -O), exact operator/preflight/review
digests and existing exclusive lock. Parent regenerates only reviewed bytes and invokes once;
inspect durable result, then normal monitoring only for a submitted intent. Preserve every
artifact/charge, no generic reset/checkpoint rescue/new archive. Owner exception already
authorized, no new owner/full/Astra release. Original scientific/final-result-review gates remain.

Scoped offline make check PASS: Ruff300files/60tests, CPU2.98seconds; independent evidence/
operator probesCPU.64seconds plus subsecond contract/finite-stream check. Total under180CPU
seconds. Final record/receipt checks/commit follow; clean checkout returned to parent.

Final records/receipt offline make check PASS: Ruff300files/14config-repository tests;
exact receipt/operator/preflight/config hashes and git diff --check verified. Records-only
PASS commit follows; parent resumes sole writer for the exact authorized one-shot invocation.

## 2026-11-05: sole reviewed infrastructure retry launched

Parent resumes sole writer after clean1d84d62 reviewer handback. Exact packet54060dc/one-shot
operator/preflight/source gate PASS, independently reproduced on seven scratch scenarios;
original scientific PASS retained. Invoke exact operator once with PYTHONOPTIMIZE=0 and gate/
preflight paths. Fresh exact absence/OOM/source and resource checks pass; immutable inspection
record/one-shot marker appended before clearing only resolved stop and invoking existing launch.
Live S3/platform/whole-family capacity pass again; no flush needed (RAM admission passed).
Launch `open-seed0-retry1-exp038` from pinned base/full unchanged recipe/dose, no adapter resume.
Both attempt histories and every spent charge retained. First run not admitted, no W/effect.

Start one detached coordinator-v3 under caffeinate, exclusive intent/PID/start receipt and
coordinator-v3.log in artifacts. Read-only progress confirms retry container up and weights
loaded; renewed observation heartbeat, source verifier exact, no pending/stopped state.
Technical inspection/launch receipt committed in EXP-038 results/infra-retry-launch-v1.json;
normal manifest/S3 receipts accompany it. Previous runtime sources remain producer4a2d6ba,
monitorce47784, no source-contract transition. No second infrastructure retry remains.
Future connection reliability is unproven; fixed1hrecovery and all other stops remain binding.
The Mac/control connection must stay available for the automatic chain; no VPN/network setting
changed. Do not run the one-shot operator again or reset any marker/attempt/cost.

Next: existing coordinator/normal full family/full-cache/analysis gates, then independent
result review if complete; otherwise preserve finite failure and stop without a primary branch.
STATUS/REGISTRY aligned, final checks/commit follow. Disposition continue, no owner approval
needed; experiment remains incomplete, sole infrastructure allowance consumed.

Final scoped offline make check PASS: Ruff300files/14config-repository tests, diff check clean.
Committed running handoff follows; preserve active source and all old/new receipts/artifacts.

## 2026-11-05: owner authorizes future-job resilience and exact recovery build

Owner explicitly requests implementation while the first complete training is running:
future Spark training must survive temporary Mac unavailability, and full recovery checkpoints
must permit continuation from committed progress. Owner authorizes an implementation subagent
and independent reviewer afterwards. Current trainer remains untouched; no model/recipe/W/C/
orientation/threshold or old Results change. This prospectively supersedes the transport-only
abort policy for the new integration after versioned ADR/config and fresh review, not by
silently rewriting EXP-038's frozen registration. No additional from-scratch retry is granted.

Initial main checkout clean373726a. Sole implementation writer OpenAI Sol/high works in
isolated branch feat/spark-durable-recovery at /private/tmp/evalaware-durable-recovery from
that base. Root owns this live checkout and supervises the existing job. No worker edits to
live runtime/config/ledger; no worker remote/model action. Fresh independent Sol/high reviewer
starts after concrete build, scoped to engineering/registration/numerical integration; no
routine Astra/full direction repeat. Existing full-cache retention and historical artifacts
remain. Future managed-recovery retention preference is requested separately because it can
retire newly created generations; no real artifact deletion is authorized pending that answer.

Finite engineering envelope remains inside existing400Spark/64local hours and storage caps:
at most2additional local elapsed-compute hours for build/tests/review/CPU integration, and a
conditional at most2.5Spark hours for one bounded native parity smoke only after fresh pre-use
PASS and when the current trainer has ended and fresh S3/remaining-capacity admission passes.
No concurrent own GPU job, download, paid platform or new primary score. Worker reserves
EXP-039 smoke before model use; synthetic torch modules/unit tests allowed beforehand, no
HF/model-loading smoke before its gate. A failed parity/identity/resource check stops rollout;
no seed/endpoint/sign rescue or expanded scientific family. Measure full optimizer/dtype/state
and temporary-generation peak storage rather than declaring checkpoints cheap.

Immediate owner-authorized control-plane hold: under the existing local lock record a future-
submission hold and stop only the local automatic coordinator, without pending_stop or any
remote termination command. The already launched Spark job keeps its existing detached host
wall cap and monitor. This hold prevents the old dispatcher starting a next condition before
reviewed rollout, and does not reset attempts/charges or mark a model failure. Root reads live
health/progress while building; admission of the current endpoint retains its legacy source
and complete original host/producer evidence. New source integration activates only at a
verified between-job boundary with an exact reviewed transition receipt.

Owner explicitly adopts the recommended managed recovery retention: two latest full states
for an unfinished job, retire only older new managed generations after atomic new commit,
and retire optimizer/RNG recovery state after successful final admission. Preserve all
canonical quarter/final LoRA snapshots, historical artifacts and full activation caches.
No further cleanup permission needed for exactly this new namespace/policy; no old file
cleanup authorized. Production full-state cadence aligns the existing quarter boundaries
including final244; canonical weight counterparts are pinned before final state retirement.
Max rollback is the preceding committed quarter (up to31steps), not the interruption instant;
physical replay/time is separately accounted, logical dose remains unchanged.

Read-only actual safetensors-header census of existing EXP-020 open seed0final:448F32tensors,
319,815,680trainable parameters, file1,279,323,952bytes. Weights plus two same-F32 moment arrays
have3,837,788,160byte payload before scalar steps/buffers/RNG/serialization. Moment dtype/actual
checkpoint size and temporary third-generation peak require new integration measurement;
these counts do not establish7Bwrite throughput or cheap storage. Old source/caches unchanged.

## 2026-11-05: root finishes isolated build, fresh review launched

Main checkout initially clean6efc356; live producer/monitor/ledger hold unchanged. Worker
OpenAI Sol/high exhausted shared usage before final checks; root explicitly resumed sole
isolated write ownership, completed native read-only admission/negative tests and froze
`ecabce7` on feat/spark-durable-recovery at /private/tmp/evalaware-durable-recovery. This is an
isolated build, not adopted live runtime. Added ADR-0042, full-state recovery/resident safety,
finite logical/physical attempt integration, actual legacy4a parity and EXP-039 planned native
smoke/checker; preserve W/C/readout/recipe/Results/full caches/old artifacts. Accepted managed
latest-two rotation remains confined to the new namespace. Native model never constructed.

Scoped offline make check PASS in isolated source: Ruff318files,231tests in29.62seconds,
including real.env scan, actual CLI/factory/consumer identity, stochastic CPU full-state
resume, crash publication/quarantine, native admission negatives and legacy command regression.
Final14config/repository tests PASS. No paid/provider fallback. Fresh independent OpenAI
Sol/high reviewer durable_recovery_preuse_review launched with no inherited worker context,
exact373726a..ecabce7 range and repository evidence only, combined integration/pre-use/native
and boundary/resource scope. Reviewer is sole writer of isolated review records; root retains
this main checkout and read-only live supervision. No required independent PASS is presumed.

Read-only correct Spark-B progress reports retry1running209/244; no remote stop or duplicate
launch. Future owner submission hold stays until legacy endpoint admission and exact reviewed
source/native/resource bridge. Existing job uses its old quarter weight snapshots, not the
new recovery code. No full native state/CUDA parity/packed throughput claim follows from CPU
tests; native smoke waits for job completion/free S3 and pre-use gate. Next: review/fix/recheck
changed risks, then fixed once-only EXP-039 at the verified boundary. Disposition review.

## 2026-11-05: independent findings repaired in isolated source

Fresh reviewer ce99209 independently reproduced two fail-before-use gaps in ecabce7: native
admission could pass absent physical rollback proof, and checkpoint continuation lacked a
whole-remaining-family compute forecast. Root regained sole isolated writer, repaired exactly
R1/R2 and committed56cb072. Native producer/consumer now bind actual journal/interruption/
checkpoint3 hashes and exact update4/partial5/replay evidence; initial and continuation paths
share the family forecast with current suffix/I/O replacement and all later jobs/reserves.
Actual-consumer negative cases include self-consistent rehashed malformed proof and395spent
hours with a fitting current suffix but an impossible family. Original resource/attempt/retry
and scientific contracts remain. Full details/tests live in the isolated batch/review record.

Scoped offline make check PASS: Ruff319files/246tests29.78seconds including real secret scan;
no native model, remote mutation or deletion. Same independent reviewer owns targeted changed-
risk re-review at56cb072; no native/checker/source-bridge PASS presumed. Main runtime unchanged.
Read-only live retry1now214/244, ETA117.9minutes; minimum available memory healthy/OOM0 at last
full host query. Future owner hold retained. Next native smoke remains gated on current legacy
completion/admission and fresh review/S3/whole-family time/storage admission, no owner action.

## 2026-11-05: isolated recovery native pre-use PASS, live endpoint still running

Root leaves main runtime untouched, initially cleana464033. Independent targeted review
found R3 native tuple/list identity persistence mismatch before any7Buse. Root canonicalized
RecoveryStore identity without caller mutation/digest change and added repeated-commit/fresh-
restore plus full actual-schema stochastic CPU producer-to-physical-proof integration.
Correction1ccc527, isolated scoped make check PASS248tests29.98seconds/Ruff319/real.env scan.
No model-loading/native/remote action or real cleanup. R1/R2 remain addressed; no protocol,
W/C/readout/recipe/Results/cache/attempt/spent retry change.

Fresh original independent Sol/high reviewer completed targeted R3 review, independently
reproduced original native-schema counterexample now passing, checked all313runtime files
against exact source and65selected tests13.49seconds. PASS review head00e9ebe, isolated branch
feat/spark-durable-recovery clean and returned to root. Record/receipt checks14tests/Ruff/real
secret scan PASS. Shared OpenAI/Sol family/provider limits disclosed in its records; no
routine Astra/full review or review-of-review. Independent records and gate remain in
/private/tmp/evalaware-durable-recovery (also available via git show00e9ebe:<path>).

Exact source1ccc5270f11c6f6ffdf192282c99b337c478b371; gate
experiments/EXP-039-s3-durable-recovery-smoke/results/preuse-review-v1.json,
SHA2569042dfe9f5bd3d5dd3893ba7a80832c09820dbf6399b62edb5a4fc5f8d44be85.
Review docs/log/2026-11-05-review-durable-recovery-r3-pass.md. Native-only permission true,
future-source/conditional-bridge permission FALSE. Native7B/CUDA/full-state byte/time/real
resource fit remain unknown; EXP-039 NOTRUN. Current legacy read-only progress217/244/healthy
at last query. Owner future-submission hold remains exactly unchanged.

Runnable continuation without a new owner permission:
1. Keep this main runtime until ended current container is verified absent; under original
   coordinator lock verify source, use legacy Runner.finish with exact ended reading to fetch/
   admit that endpoint and retain owner hold. Do not call old coordinator run/clear its hold.
2. At that free-job boundary bring exact reviewed runtime/config bytes from isolated branch
   into live checkout, preserving all current docs/log history. No new source edits; archive
   and stage exact1ccc527. This changes local tools for the next gate, not the ended producer.
3. Follow native-only gate and review's fixed native_command/normal S3/reserve/manifest/
   detached-wrapper procedure ONCE. Fresh whole-family compute/storage/cumulative admission,
   no other own GPU job/download. Enforce9000seconds TOTAL/35GBpeak including the finite
   cleanup/fetch/check allowances; keep intent on uncertain response and poll, never resubmit.
   Fetch all21native_metadata_files plus normal complete host/watchdog metadata, run exact
   check_durable_recovery_smoke consumer. Charge all actual staging/native/control overhead;
   close the separate local engineering charge conservatively (full reserved2hours is allowed).
4. On successful fixed smoke, obtain targeted changed-risk review of actual admission,
   resource/I/O/retention evidence and concrete old/new source bridge. Only that review can
   release upgrade-durable/clear the exact owner hold for remaining jobs. No future digest or
   resource proof may be invented; failure retains finite stop, artifacts and charges.

Disposition continue at legacy endpoint boundary; no owner input required. Main STATUS records
this split between reviewed isolated build and unchanged live runtime. Main record checks and
commit follow; both checkouts must remain clean. This is a checkpoint, not native success or
completion of EXP-038/the research batch.

## 2026-11-06: autonomous continuation toward the next training boundary

Owner explicitly repeats autonomous continuation and launch of the next training without a
new permission. This reconfirms the accepted remaining EXP-038 family; it does not waive
native-only/pre-use/post-native bridge gates, resource ceilings, finite failures or the spent
from-base retry. Main starts clean3a0ddda; isolated recovery branch clean00e9ebe. Root remains
sole writer of both, no agent writing concurrently. Project-context skill consulted for
operational hints only; independent reviews retain repository evidence only.

Current legacy producer/source verified unchanged; full read-only host query retains healthy
RAM/kernelOOM0 and running state. Finish is not presumed. Prepare a one-shot operational
wrapper around original Runner.finish, under the original lock/hold; while running it only
polls, and on verified successful end/absence it admits the original endpoint without clearing
hold or calling old coordinator.run. Native orchestration composes the exact reviewed package
consumers in /private/tmp/exp039-rollout-20261106; no new numerical/scientific runtime changes.
The native source remains isolated through staging/smoke; main runtime need not merge until
the actual reviewed source bridge. This preserves an unchanged legacy tool path.

Native-only gate exactSHA/source/config checks PASS offline,313runtime files/21proof paths.
Operational preflight will reserve35GBnative peak and whole-family compute/storage, including
a conditional fixed canonical-native retention forecast; actual retention/I/O/admission still
must pass before future use. No native model constructed or source staged yet. Guarded flush
at most once at the verified free boundary only if fresh S3 fails on memory. Every intent/
resource/staging/fetch/charge receipt is preserved; unknown response never becomes resubmit.
Next: original endpoint admission, once-only EXP-039, actual result/bridge review, then next
training if all finite gates pass. No owner input is pending.

## 2026-11-06: legacy trainer ended, original final-adapter fetch active

Original source verified; cumulative host poll confirms retry1exit0, container absent,
kernelOOM start/end0 and healthy retained minimum RAM. Under the original exclusive lock,
main legacy Runner.finish is fetching the canonical final adapter and metadata; process is
active, admission not presumed. Source/monitor/owner hold/attempt history unchanged. No W or
capability score read, next measured training remains the registered blockedseed0.

New operational wrapper composes exact reviewed native consumers, outside runtime source.
A narrow independent check found stale prepare-to-launch resource admission and nonsticky
unknown flush state before any use. Root corrected both: full fresh launch source/platform/
peak/family checks and durable ledger.flush_pending plus receipt-bound local resolution,
actual named no-op code10. Eight scratch control tests pass. Same independent reviewer owns
narrow operator recheck at its exact SHA; no native source/model/staging/flush/launch has run.
Core native-only source1ccc527/gate00e9ebe remains unchanged; no future-source bridge PASS.
Parallel work remains within finite local engineering envelope. Next: complete legacy
admission, verified once-only native operation, actual result/resource/bridge review, then
next authorized training without another owner permission. No owner input pending.

## 2026-11-06: admitted first endpoint; known pre-model native failure retained

Original Runner.finish admits the legacy final endpoint, canonical adapter fetched/verified;
technical projection results/legacy-open-seed0-admission-v1.json records exact identity and
cumulative resources, no W/effect/capability conclusion. Source4a/monitorce and failed attempt/
quarter snapshots remain. Owner hold retained. Reviewed native operator passed fresh resources
and one guarded flush, raising availableRAM from42to68GiB, then submitted once at exact1ccc527.

Actual native host fails at journal.open before Popen/Docker/model: shlex.quote preserves literal
$HOME in a normal Python argument. No watchdog/native output or numerical exposure. Failure
host files/intent/manifest and all charges retained in artifacts/EXP-039; versioned redacted
projection and exact hashes in isolated EXP-039. No parity/effect/cheap-training inference or
model rerun. Initial registration/gate cannot be reused. This is a technical STOP, not success.

Root builds minimal path fix plus actual Bash expansion tests. Independent reviewer read-only
protocol disposition permits considering necessary-code-fix build/version/review/resumption
only with independently proven known zero exposure, exact new source/config/operator and
remaining original budget. Prospective results/v2 reserves600prior diagnostic/startup seconds,
120new control,7920native,60cleanup,300shared fetch/check: original9000seconds/35GB/400h/64h,
not renewed. No numerical algorithm/input/tolerance/seed/recipe/W/C/old Results change, no third
startup/numerical rerun. No execution release presumed; concrete packet is still being frozen.
After exact new pre-use gate and actual native success, actual-resource/retention/bridge review
still gates next owner-authorized blockedseed0. No new owner permission needed for build/review.

## 2026-11-06: frozen startup-repair review resumed after allowance reset

Last night root freezes isolated dce07d3/coreaceb804/operatordigestc0bc4eed and requests exact
independent review. Reviewer turn fails immediately on shared usage limit; no v2gate is
issued and no native/full training starts. No paid/API/provider/Claude fallback or self-review
substitution. Main remains cleanb1ce99c, original endpoint admitted/hold retained; no active
study attempt/pending stop/flush. All v1failed records and frozen v2plan remain.

Owner asks status; actual time now2026-11-06T07:13UTC is after the announced reset, so root
retries the same independent Sol/high reviewer context once with the exact frozen packet.
Reviewer alone may write isolated review records; root owns main. This resumes already
explicitly authorized work without an owner permission question. Core/operator are unchanged;
prospective startup execution and next full training still need their finite technical gates.

## 2026-11-06: explicit owner timing decision implemented, exact rebind pending

Owner replies to manual cleanup notice: "I will delete later; so this is not a blocker."
This prospectively changes timing, not measured free space or the20GB/133GBlimits/full caches.
Isolated acceptedADR0043 records remote/native current next-write+20GB admission and full
remaining-allocation check before any local extraction intent/directanalysis use. No cleanup
performed/presumed. Earlier independent5d3e325 passes actual knownzero-exposure failure/source/
operator/resumption proof; its old exactsource cannot be silently reused for the new policy.

Root implements and freezes core58840d5/operator10b805a3 on isolated750eaf8. Configoptinbool,
historical/default fullguard retained; native metadata100MBbound+20GB andartifactceiling,
remotejobs conservative nextwrites+20GB, fullallocation fresh beforelocalphase, directconsumer
requires that coordinator token. No training/graph/optimizer/W/seed/recipe/9000scope change.
259tests35.36sPASS, targeted77/17/33tests+Ruff320/real.envscanPASS. Currentcontroller package
checks use fake transport/ordinary CPU, no model. New receipts explicitly say full future
headroom UNCONFIRMED. Oldrecords/Results/operator snapshots are preserved unchanged.

Original fresh independent Sol/high reviewer now owns isolated minimalresource-risk/exact
source/config/operator rebind; no repeatfullactual9artifact/direction/Astrareview or newowner
question. Main current source remains old4a/monitorce; firstendpointadmitted, hold/attempts/
charges/fullcachechoice retained. Nativev2/fullnexttraining neverlaunched. Next: exact gate,
actual freshresources then once-only unexecuted numerical procedure, actualresult/bridge
review, upgrade/startblockedseed0 without another ownerpermission. No owner input pending.

Owner's explicit later-cleanup reply is adopted prospectively in isolatedADR0043/core58840d5:
current bounded writes+20GB/133GBcap now, actual fullremaining cache space before localphase.
New separate operator10b805a3 reports future space unconfirmed; no oldgate/code silently
changed. Main remains old/held/admittedfirstendpoint, no new native or model. Existing reviewer
checks only new timing/source/config/operator risks. A stale local-phase token is being
hardened so direct analysis also measures actual headroom rather than trusting historical
admission; this is pre-use engineering within the owner-selected timing, not an owner block.

## 2026-11-06: exact owner-timing gate passed; native v2 in progress

Isolated independent cf01c39 passes exactcore8fe2be7/operator1c05d0fa/recoveryconfig89259999,
gate e7e07136. Actual stale-token guard tests and source/config/operator binding pass. Owner's
later-cleanup answer changes allocation timing only: current writes+20GB/133GB now, fresh full
cache allocation before local extraction/direct analysis. No cleanup or future capacity presumed.

Root submits unique durable-recovery-seed1000-startup-resume1-exp039 once08:19UTC after fresh
prior failure/source/platform/S3/storage/time guards. Launch receipt committed isolatedee4f946;
original9000seconds/35GB includes prior600/control120/native7920/cleanup60/sharedfetch300.
Read-only08:31UTC poll confirms live container/noOOM, open parity/interruption/continuous proof
files and blocked identity exist. Numerical admission is not presumed from file presence.
Main old runtime/hold and admitted legacy endpoint remain unchanged. Next: exact bounded
fetch/check after success, actual-result/resource/retention/concretebridge independent review,
then next authorized blockedseed0 without another owner question. No third startup/numerical rerun.

Main handoff snapshot self-check: full make check PASS, Ruff300files/1191tests111.41seconds;
runtime remains old and held. Isolated launch-record check PASS14tests/Ruff320, committedee4f946.

## 2026-11-06: admitted native v2; independent actual bridge review active

Exit0/up0/wrapper0/noOOM verified; exact deferred operator fetch-check runs once and admits
all30small host/native proofs within78.957seconds/shared300. Isolated7a2bf02 commits native
actual-result-v2 and concrete bridge-request-v2, README/REGISTRY/status/batch. Full isolated
makecheckPASS1260tests127.63seconds/33optionalartifactskips/Ruff320; separate actualmain.env-value
scanPASS. No runtime/config change since exact8fe2be7. V1failure/charges remain untouched.

Original independent Sol/high reviewer receives sole isolated ownership for actual result,
resource/retention and concrete future-source bridge, not another full/design/native review.
Requested gate binds old onlyopen0admission/sourcecontract, exact configs/nativeadmission,
all six extra remote paths. Native charges conservatively include old600 +resident1101.515
+fullcontrol120/fetch300 reservations; localengineering full2hours. Package resource projection
fits400h/200GB; later full-cache local space remains explicitly unconfirmed underADR0043.
Main runtime stays old/held; no active study attempt/old coordinator. Next after exactPASS:
merge exact source at freeboundary, preserve admission/history/costs, explicit upgrade, then
nextblockedseed0 without owner question. No automatic model rerun or historical deletion.

## 2026-11-05: isolated durable-recovery implementation checkpoint

Scope/owner adoption is the preceding entry and main commit6efc356. Isolated checkout began
clean373726a; OpenAI gpt-6.1-sol/high implementation worker wrote only this checkout. Worker
hit the shared usage limit before final checks/commit; root resumed sole write ownership and
finished native admission/negative tests. No paid/API/provider fallback, remote mutation,
model construction, new score, main runtime change or real artifact cleanup occurred.

ADR-0042/config implement the accepted future-job watchdog and latest-two managed full-state
policy. Exact legacy4a snapshot and byte pin support numerical parity against the actual old
train_rows. CPU synthetic tests compare old/new uninterrupted and stochastic interrupted/
resumed trajectories, including optimizer/scheduler/RNG/logical target exposure. Publication
fault tests retain/quarantine incoming/orphan evidence before replay, never silently adopt it.
Physical journals preserve completed uncommitted updates/partial microbatches and old stream
tails; 36,000event reservation covers the actual244x64 schedule plus one worst rollback.
One inspected continuation per future logical job retains cumulative20hour/family charges;
unknown submission/disconnection never silently becomes a new launch or resets a retry.

Factory/source bridge preserves old producer/Attempt, resolves future physical segments into
one verified logical endpoint for capabilities/fresh final admission, and clears ONLY the
exact owner future-submission hold at a verified boundary. Resident health history, finite
flush at physical boundaries, all source/input/platform/canonical/retirement and whole-family
resource gates remain binding. New native EXP-039 is planned, not run: pinned7B/r128/bf16/
SDPA stochastic synthetic comparison,8fresh processes, full244schedule/6executed steps,
exact equality only, total<=2.5Spark hours including300second admission reserve,35GBpeak.
Its read-only admission rejects failed inspection, missing/invalid numerical evidence, changed
host commands, retained managed payloads and changed canonical weights. Local synthetic
fixtures test that checker; they are NOT native success or measured7Bserialization evidence.

Read-only live progress during root continuation: retry1running209/244, source stilllegacy;
no stop issued. Local future-job hold retained. Root tests use isolated PYTHONPATH/sharedvenv
with uv--no-sync/offline and ignored.env link for the real secret scan; no dependency sync.
Final scoped make check and exact review handoff follow. Unchanged W/C/readout/recipes/Results;
full activation caches and old canonical artifacts preserved. Disposition review, not rollout.

Final isolated scoped offline `make check` PASS: Ruff318files and231tests in29.62seconds,
including actual CLI/factory/244step admission identity, original runner/default command
regressions, native admission positives/negatives and real.env-value scan (no skips). Source
and documentation diff checks clean;34lineSTATUS. CPU synthetic checks do not establish CUDA
parity or native throughput. Only source/config-bound fresh independent review can release
EXP-039; current legacy trainer/hold remains unchanged. Commit follows; reviewer becomes sole
writer of review records in the isolated checkout. No automatic review of that review.

## 2026-11-05: fresh durable-recovery pre-use review requires two fixes

Fresh independent OpenAI Codex reviewer, requested Sol/high, reviews exact clean isolated
`373726a7e29bb90c778b91cbcb7f0496ca383471..ecabce74cf4caa866e9706f65b361e3c49849556`;
[distinct combined engineering/numerical/EXP-039 pre-use record](2026-11-05-review-durable-recovery-preuse.md).
Same requested worker/reviewer model/family/provider disclosed; fresh context does not claim
cross-family validation. Parent paused isolated writes; main/live runtime never modified.

**FIX-BEFORE-USE:** actual native checker accepts missing physical rollback proof; actual
continuation resource consumer checks only current suffix/cumulative allowance rather than
whole remaining-family compute reachability. Independently reproduced both with scratch
invented metadata/fake transport: native PASS with no physical/interruption records; accepted
395charged-hour plus1.01hour current receipt despite a much larger pending family. These are
engineering counterexamples, not actual native/resource observations or scientific numbers.
Legacy4a snapshot independently byte-exact. Selected recovery/control/CLI/retirement/native
admission tests pass, including stochastic CPU parity and full244step logical-consumer joins.

No native/checker/conditional bridge PASS issued; EXP-039 not run. Parent repairs R1/R2 and
negative actual-consumer tests within the existing finite scope, then requests targeted
changed-risk re-review in this context. No new owner decision/full/Astra repeat or review of
this review; original scientific/final-result review remains. Native bytes/CUDA/throughput
remain unproved; future smoke still waits for current legacy admission/free S3/source gate.
No HF/model/remote/deletion action; current producer4a/monitorce47784/hold/charges preserved.
Reviewer owns records only until final checks/commit; then parent resumes sole isolated writer.

Final record-only scoped offline `make check` PASS: Ruff318files and14config/repository tests
in0.62seconds, including the real ignored.env-value secret scan without skips. Selected
recovery tests and independent scratch probes also PASS as specified in the review; the two
counterexamples are the blockers. `git diff --check` clean; STATUS34lines. No scientific score
or native resource spent. Reviewer commits only the three review/status/log files and hands
back a clean isolated checkout; disposition continue engineering, no rollout release.

## 2026-11-05: root repairs independent pre-use findings R1/R2

Reviewer ce99209 returned isolated checkout clean and sole write ownership to root. No native
or rollout PASS was issued; current trainer/legacy source/owner hold remain unchanged. Repair
R1 adds actual native physical-proof admission: both prefix/resume streams and uninterrupted
stream, exact producer hashes/order/rows/target counts, host time range and sequential fresh
processes, checkpoint3 identity in interruption/retirement, update4/partial5 and numerical
replay4..6. Receipt binds all fetched metadata. The smoke producer now records interruption
journal digest; no existing result was rewritten. Missing/corrupt proofs STOP, including after
all producer-declared hashes are recomputed. Actual stochastic CPU train_rows journals also
exercise the fixed event consumer; invented fixtures do not establish native success.

R2 factors shared entire-family compute forecasting into initial capacity AND continuation
resources. Already charged attempts/physical time/gaps remain; replace the pending current
logical job with its suffix plus native I/O, reserve every later job and existing retry/fetch/
launch/cleanup overhead. Actual submission-path negative refuses395spent hours plus fitting
~1hour suffix while the remaining family fails; fitting-family positive still submits once.
No unknown resubmission, extra retry, seed/endpoint/recipe change or real deletion. Targeted
checks/commit follow, then re-review changed risks in the existing independent reviewer context.

R1/R2 final scoped offline make check PASS: Ruff319files/246tests in29.78seconds, real.env
scan included. Diff check clean; no native/remote/model action. Freeze correction commit and
return sole isolated ownership to the existing fresh independent reviewer for changed-risk
re-review. Current main runtime remains ab86540 docs-only over legacy source; hold retained.

## 2026-11-05: targeted R1/R2 review finds actual native identity incompatibility

Original fresh independent OpenAI Codex Sol/high reviewer context owns isolated records only
for clean correction rangece99209..56cb072; [distinct targeted record](2026-11-05-review-durable-recovery-r1-r2.md).
R1 physical-proof and R2 full-family compute corrections address the initial counterexamples;
independent selected53tests PASS in12.90seconds, including semantic proof negatives and actual
continuation submission/capacity controls. Same-family/provider limits remain disclosed.

**FIX-BEFORE-USE at56cb072:** independent full actual-native-row-identity CPU integration
finds R3: `asdict(PackedSequence)` tuple fields become lists in persisted JSON, while
RecoveryStore compares decoded identity with its unchanged original object. Actual save0
then save3 fails with wrong-identity; separate minimal reproduction confirms the cause.
This is an actual producer/store mismatch, not CUDA nondeterminism or a scientific result.
No native PASS receipt/checker/bridge release. Parent repairs stable identity and full
producer-to-proof integration, then targeted changed-risk review in this context. R1/R2
otherwise need no wholesale repeat. No new owner choice/full/Astra/review-of-review.
No HF/model construction/remote/native/deletion/new score; legacy runtime/hold untouched.

Final targeted-review record-only offline `make check` PASS: Ruff319files/14config-repository
tests in0.66seconds with real.env-value secret scan, no skips. Diff check clean; STATUS34lines.
Commit these three records and return clean isolated sole write ownership to root. Native
resource use remains zero; no numerical/scientific/source repair by reviewer.

## 2026-11-05: root repairs R3 native identity persistence

Targeted reviewer d151e3e returned clean sole isolated ownership. R1/R2 addressed, but its
independent actual native-row CPU integration exposed tuple/list identity mismatch at second
publication: asdict(PackedSequence) retains tuples, decoded JSON uses lists. Root canonicalizes
identity once in RecoveryStore via finite JSON roundtrip before digest/comparison; caller data
remains untouched, canonical digest preserved. No native state exists to migrate/overwrite.

Added actual tuple-identity repeated-commit/fresh-restore regression and complete stochastic
CPU producer-to-verify_native_physical integration with the native row/schema/schedule shape,
committed3/uncommitted4/partial5/freshresume4..6. It compares full functional optimizer/model/
scheduler/RNG/log equality before the actual physical proof consumer certifies24logical versus
30completed physical targets,7physicalupdates/1unfinishedmicrobatch. Synthetic model/token IDs
and weight container are declared test fixtures, not7BCUDA/PEFT proof.35focused tests PASS.
Final scoped checks/commit follow; targeted R3 review in the original independent context,
no owner action/new design/fresh experimental variant. Main current trainer/hold unchanged.

R3 final scoped offline make check PASS: Ruff319files/248tests in29.98seconds, actual.env
scan included; diff check clean. Native/source-bridge hold remains. Correction commit follows;
return isolated sole writer to existing independent reviewer for exact R3 changed-risk check.

## 2026-11-05: exact durable source passes native pre-use after R3 correction

Original fresh independent OpenAI Codex Sol/high reviewer context covers correction
d151e3e..1ccc527 and combined373726a..1ccc527; [distinct R3 PASS record](2026-11-05-review-durable-recovery-r3-pass.md).
Independent original actual-native tuple identity save0/3/freshload3/save6 now passes with
unchanged caller/digest and nonfinite rejection.65selected tests PASS in13.49seconds, including
full actual tuple-identity stochastic CPU producer-to-physical-proof consumer and R1/R2
semantic/continuation/actual CLI controls. Same requested model/family/provider limits retained.

**PASS for exact source1ccc527 pre-use and one bounded EXP-039 native smoke**, bound by
`EXP-039/results/preuse-review-v1.json`. R1/R2/R3 resolved. Receipt binds exact full source,
native/recovery/study config digests; allow_native_smoke=true, allow_future_source=false,
post-native changed-risk review required. Checker accepted as the required read-only evidence
consumer; no actual native success, future digest or prospective conditional bridge invented.
Native smoke waits for unchanged legacy endpoint admission/free-job boundary/fresh S3 and
whole-family resource admission; all charges/35GBpeak/finite total scope remain binding.

No owner decision/full/Astra repeat/review-of-review. After native, targeted actual result/
resource/retention and concrete source-bridge review before clearing the exact owner hold.
Original producer/monitor/attempts/spent retry/caches/scientific gates retained. Reviewer
performed no HF/model construction/native/remote/deletion/new score. Record/receipt checks
and clean handback commit follow; then parent resumes sole isolated ownership.

Final staged record/receipt offline `make check` PASS: Ruff319files/14config-repository tests
in0.57seconds, real.env-value scan includes staged new JSON/records with no skips. Independently
verified all313archived runtime files equal exact1ccc527 and the receipt's dataclass digests,
native-only flags and hash-mounted command. Pre-use receipt file SHA256 is
`9042dfe9f5bd3d5dd3893ba7a80832c09820dbf6399b62edb5a4fc5f8d44be85`.
Diff check clean; STATUS34lines. Commit and clean sole-writer handback follow; no future
training/source rollout release or native resource use.

## 2026-11-06: new EXP-039 operational wrapper requires corrections

Original independent OpenAI Codex Sol/high reviewer context checks new scratch operator
`/private/tmp/exp039-rollout-20261106/native_operator.py` at exact SHA
`7e89e07e8f1b93a31535ddf0c709b23b76cb22b19d0fa86233758cfe6e8c6ddc`, on clean00e9ebe;
[narrow operational review](2026-11-06-review-exp039-native-operator.md). No repeated scientific
gate, source/config/model/native/remote/main runtime change. Root paused operator/isolated writes.

**FIX-BEFORE-USE for new glue:** launch refreshes only ordinary S3, omitting complete peak/
family/cumulative/platform/staged-source admission after prepare; unknown guarded flush is
not sticky in the shared ledger or checked before a later healthy-RAM prepare. Independent
actual-main scratch/fake-transport probes reproduce both: SUBMITTED after only S3; new
prepared record/two fake uploads despite unresolved old flush intent. Also correct inspected
flush-code tuple0/4 to0/FLUSH_NOTHING_DONE(10). No real operator/flush/native action occurred.

Parent repairs bounded operational risks, freezes actual new SHA and requests targeted
operational recheck. Exact1ccc527/native-only receipt remains valid; it does not approve
this new wrapper or any future-source bridge. Post-native actual evidence/bridge review
and all original scientific gates retained. No owner choice/full/Astra/review-of-review.
Records/checks/commit follow, then root resumes sole operator/isolated ownership.

Final scoped offline record `make check` PASS: Ruff319files/14config-repository tests in
0.58seconds with real.env-value scan; diff check clean, STATUS34lines. Both new-glue
counterexamples used only temporary files/fake transport and under one CPU second of final
successful probes. Commit records only and return clean ownership; native remains held.

## 2026-11-06: corrected exact native operational composition passes

Original independent Sol/high reviewer context rechecks new-glue O1/O2 on clean86a5db0;
[distinct narrow PASS](2026-11-06-review-exp039-native-operator-pass.md) binds operator SHA
`0f646f49cf297b564f1b812f01e3d6966ac3892566671efb9c400ce65e4dfb5b`.
Shared full_admission now executes after staging and immediately before launch intent with
fresh source/archive/gate/platform/resources and entire-family forecasts; pending unknown
flush persists before mutation and resolution is verified before clearing. Named code10
is correct; single intent/no resubmit and finite shared21proof-path fetch/check remain.

Independent eight actual-operator tests PASS in0.60seconds. Additional real full_admission
with actual package safety/resource functions and fake transport admits a fitting positive,
rejects peak-disk/family-compute/family-storage/cumulative-local/platform/staged-source cases.
Actual local source_check313files/native-only receipt exact. No native/remote/model/main write.

**PASS only exact operator composition, not actual native success or future-source bridge.**
Parent mechanically copies/commits exact bytes to EXP-039/results/native-operator-v1.py.txt
and verifies full SHA before execution; no review repeat for an identical relocation. First
complete unchanged legacy admission, then actual fresh S3/full resource/free-boundary checks
and one native run. Preserve owner hold/old attempts/spent retry/full caches and every charge.
Post-native targeted actual result/resource/retention/concrete bridge review still required.
No owner permission/full/Astra/review-of-review. Final record checks/commit follow, then
return sole operator/isolated ownership; no reviewer code or real remote mutation.

Final record-only scoped offline make check PASS: Ruff319files/14config-repository tests in
0.69seconds with real.env-value scan; diff check clean, STATUS34lines. Re-read exact operator
SHA unchanged after review. Commit these records and hand back clean sole ownership; actual
legacy/native admissions remain root's gated next actions, not presumed review observations.

## 2026-11-06: exact reviewed native operator preserved for invocation

Independent ea188e0 gives narrow operational PASS for exactSHA
0f646f49cf297b564f1b812f01e3d6966ac3892566671efb9c400ce65e4dfb5b.
Root mechanically copies identical bytes into EXP-039results/native-operator-v1.py.txt;
execute this versioned snapshot, not an unrecorded scratch variant. Runtime archive remains
exact1ccc527, original source/config-bound native-only receipt unchanged. Eight scratch
control tests and independent actual package preflight positive/six negative risks PASS;
reviewer record covers fresh launch admission and sticky flush. No native use by reviewer.

Main legacy endpoint actual exit0/up0/OOM0; original locked fetch/admission remains active.
No source rollout/hold clear/model construction before successful admission and exact free
resource gates. Native source stays isolated during this engineering gate. Root resumes sole
write ownership of isolated checkout, records operator/checks and commits before invocation.
Post-native actual result/resource/retention/concrete bridge review remains mandatory; next
training already owner-authorized and needs no new owner permission if all finite gates pass.

## 2026-11-06: once-only EXP-039 native run submitted

Main original Runner.finish admits legacy open0retry1 with its original producer/monitor/
identity/exposure and retained hold. Canonical final adapter local, old partial/quarter states
preserved. Technical record in main EXP-038results/legacy-open-seed0-admission-v1.json;
no W/effect/capability verdict. Native operator remains exact reviewed0f646f49/versioned2c8bdaa.

Exact operator prepare runs once: S3 memory-only failure triggers one reviewed guarded flush,
verified health/other-container/owned-absence checks; known success/receipt persisted before
ledger.flush_pending clears. Complete fresh source/platform/whole-family/cumulative/peak/local
cache gates pass again immediately before intent. Exact313runtime files/archive and gate
staged/verified. Native peak35GB and conditional fixed retention forecast fit200GB; actual
native retained bytes and I/O remain required before future-source use. No old artifact deleted.

Launch intent/manifest/S3 then normal detached resident watchdog submit
`durable-recovery-seed1000-exp039` once at2026-11-05T21:53UTC. Operator returns0; source1ccc527,
excludedseed1000, exact once-only two-condition native procedure and9000second TOTAL scope.
Immutable technical launch/preflight/flush packet results/native-launch-v1.json preserves
actual values/digests. No unknown resubmit, paid platform, download or scientific score.
Main runtime remains old; future owner hold retained. Native result is not presumed.

Next: observe fixed native procedure, ended-success/absence then fetch21proof paths plus
normal host/watchdog under shared remaining<=300second allowance, run exact fixed checker.
Stop on failure, preserve artifacts/charges. If successful, prepare concrete actual bridge
and obtain targeted independent changed-risk result/resource/retention/bridge review, then
upgrade and start next authorized blockedseed0without another owner permission. Both checkout
histories/old Results preserved. Root sole writer; independent reviewer currently idle.

## 2026-11-06: native v1 technical startup STOP; code-fix build only

Exact reviewed operator submits v1once, but host exits1before native construction. shlex.join
quotes journal's $HOME literally; watchdog journal.open precedes try/Popen, so no Docker/model/
native segment. Native/watchdog output absent. Gitignored raw failed-host artifacts and their
SHA-pinned redacted projection startup-stop-v1.json retain evidence. No native trajectory,
effect or tolerance observation. V1 is immutable technical STOP; legacy endpoint already
admitted, main source/owner hold retained. No new native/full-training execution is released.

Repair double-quotes only the known journal path; actual Bash argument tests for trainer/eval
pass without replacing HOME. Independent reviewer read-only protocol interpretation allows a
possible necessary-code-fix→build/version/review→resumption only after actual known pre-Popen
zero-exposure proof. Old gate/intent cannot be reused. Prospective results/v2/source/config/
unique-run packet preserves the numerical procedure and9000seconds TOTAL:600prior conservative
startup/diagnostics +120new control +7920native +60cleanup +300shared fetch/check. No automatic
third startup/numerical rerun. Preserve prior failed run/code/archive in all future inventories.
Freeze/check complete packet before independent exact disposition/pre-use review; no source
rollout/model action assumed. No owner input pending for the build/review work.

A scratch uv helper omitted shared-venv flags and attempted offline sync; it failed before
executing, downloaded/installed nothing and did not touch the main venv. Corrected invocation
uses explicit shared venv/no-sync/offline. Numerical/scientific inputs unchanged.

The prospective packet now pins actual raw failed-host path/hashes, independently re-queryable
old exit1/up0/native+watchdog absence and untouched first legacy admission. Numerical config
comparison excludes only operational id/run/source-budget fields and is exact; no model path
was exercised in v1. Separate config prior600+new120+native7920+cleanup60+fetch300=9000checked.
Future bridge requires both old failed-native run/code/archive and legacy scientific source;
test rejects omitted prior archive. Real Bash trainer/eval expansion tests pass. Final scoped
checks/freeze follow; old native execution gate remains unusable and no execution is released.

Final repair scoped offline make check PASS: Ruff319files/252tests31.41seconds, actual.env
scan included. No model/native resumption after v1stop. Freeze source before constructing the
exact prospective v2 operator/gate packet. No owner input, source rollout or old-data cleanup.

Prospective v2 controller additionally enforces reserved prior startup cost in upgrade; it
cannot count only the new native wall. Targeted scoped make check PASS84tests16.78seconds/
Ruff320files including control/remaining-cap/prior-inventory/charge regressions and real.env
scan. Core source frozen separately from the operator/receipt to avoid circular gate hashes.
No native/model resumption executed; old gate remains unusable. Next freeze exact operator,
then independent actual zero-exposure/disposition/source/config/operator/remaining-budget review.

Prospective operator v2 frozen against core aceb804 (314runtime files). It computes receipt
SHA only from the new reviewer-issued file and requires that receipt's exact operator/source/
config/prior-stop/prior-proof binding; old gate cannot be reused. Fresh prior ended exit1/up0,
absence and actual host/source hashes are verified before prepare/launch; all prior run/code/
archive bytes enter inventories. Original total9000 is not renewed. New prelaunch/launch
transport shares remaining120seconds; fetch/check includes cold import/control under its
shared300seconds and bounded child group. Unknown flush/submission remains sticky, no overwrite.

Operator c0bc4eed36c54002d3b6880284663a2b33fbf3340059235d8ff99269c61f2a73.
Fifteen new controller controls +14repository/config checks PASS29tests5.60seconds/Ruff320,
including real.env scan and exact314file/config/operator offline fixture binding. Fixture
receipt is test-only in scratch; it never releases execution. Core252tests earlier and targeted
84tests after prior-charge hardening pass. No native/model action after v1STOP. Freeze this
operator/test artifact, return sole isolated writer to existing independent reviewer for actual
failure/disposition/zero-exposure/core/config/operator/remaining-budget pre-use gate. No new
owner/full/Astra decision or assumed result. Main source/owner hold and admitted endpoint retained.

## 2026-11-06: actual zero-exposure failure verified; exact v2 startup resumption passes pre-use

Original fresh independent OpenAI Codex Sol/high context reviews clean2c8bdaa..dce07d3,
coreaceb804 and exact versioned operatorc0bc4eed; [distinct actual-failure/disposition/pre-use record](2026-11-06-review-exp039-startup-resumption.md).
All nine raw failed-host digests reproduce; actual historical inner/outer/launch/manifest and
host evidence match. Source/traceback establish journal.open before guarded Popen, so no
Docker/model/native numerical exposure. Original preparation/prelaunch/intent/return and313
old runtime hashes reproduce independently. V1 STOP/old intent/gate/results/charges remain.

Numerical old/new config equality and plan projection8a53 reproduced with explicit operational
field exclusions recorded in review. Real Bash trainer/eval path tests, prior charge/inventory
and exact source/operator controls pass. Independent71selected tests PASS21.62seconds; actual
v2 full_admission/package-functions positive and seven resource/source/inventory negatives
pass with fake transport. Fixture values do not establish actual current resource admission.

**PASS one bounded code-fix resumption of the UNEXECUTED procedure**, not a repeated numerical
check/new owner choice: AGENTS necessary-code-fix→build/version/review→resumption applies to
this proven known pre-model case. Fresh results/v2/preuse-review-v2.json binds coreaceb804,
operator/config and exact prior evidence; old gate unusable, allow_future_source=false.
Original9000seconds=600prior+120control+7920native+60cleanup+300shared fetch,35GB/400h/64h
not renewed. No third startup replacement/numerical rerun/tolerance rescue. Post-native actual
result/resource/retention/concrete bridge review remains required before hold clearance.

Parent reports current local full-cache headroom short; wait for fresh actual guard, no
reviewer deletion or waiver. Native not executed after v1 by reviewer; no main/remote/model
action. Gate/record checks and clean commit handback follow; parent resumes sole isolated
writer. No full/Astra/review-of-review or additional owner permission for the reviewed route.

Before review handback, owner explicitly answers the local future-cache allocation issue:
"I will delete later; so this is not a blocker" (Russian chat, root supplied). This prospectively
defers full future allocation headroom until the local phase; it does not alter measured free
space,20GBfloor/133GBceiling or full-cache retention. Exact current gate/source keeps its old
guard and does not authorize the future timing change. Parent versions accepted timing and
requests minimal changed-risk source/operator rebind before use; no owner answer is pending
and no need to repeat unchanged actual failure/numerical evidence. Reviewer changed no code.

Final staged gate/record scoped offline make check PASS: Ruff320files/14config-repository
tests in0.68seconds, real.env-value scan includes new JSON/records. Actual new operator
source_check passes against issued receipt and all314runtime files; exact hash-mounted
commands match, total9000/no-third/no-future-source flags verified. New gate SHA256
`818250da92263a3a0547a2dddc893c217dbd5474e3b3cc34c3fe369c94297858`.
Diff check clean; STATUS34lines. Commit records/gate only and return clean sole ownership;
new resource-timing code still needs version/rebind and no native execution is presumed.

## 2026-11-06: owner explicitly defers future-cache headroom timing

Owner answers the measured~1.48GBfuture-allocation deficit: "I will delete later; so this is
not a blocker." ADR-0043 accepts timing option2without another permission: bounded current
local writes +20GBreserve and133GBartifact cap now; actual full remaining cache allocation
freshly verified BEFORE local extraction/analysis. Full caches and ceilings remain; cleanup
is not reported as measured or performed, no general deletion permission is inferred.

Independent reviewer5d3e325 completed actual zero-exposure/failure/resumption/coreaceb804/
operatorc0bc PASS after quota reset. Old exactgate still uses old allocation guard and is NOT
reused with this timing change. Root regains sole isolated ownership, versions operational
flag/id, optional capacity policy/default-historical behavior, mandatory late full-cache gate,
and a separate exact operator snapshot. Numerical training inputs/algorithm/9000scope unchanged.
Only new timing risks/source/config/operator binding need targeted re-review, not the completed
actual9artifact/numerical-projection/full direction review. No native v2/model/training launched.

Timing implementation scoped offline make check PASS259tests35.36seconds/Ruff320files,
actual.env scan included. Current-write/floor/ceiling/default-historical behavior and pre-local-
intent full allocation stop are exercised. No native v2/model or source bridge use. Freeze
resource-timing core separately, then bind a separate operator snapshot/fresh gate; preserve
prioraceb804/operatorc0bc/gate818250without reuse or edits. Scientific/9000scope unchanged.

The direct analysis entry is also gated by the coordinator late-allocation token under the
opt-in deferred policy; no new local intent/cache can bypass it. New current-metadata native
preflight positive/negative controls use real package resource functions/fake transport and
show false future-confirmation/current20.1GBbound, unchanged ceiling/floor and historicalmode.
Timing/source policy leaves training/graph/optimizer/W mathematics untouched. Source freeze
and exact new operator rebind precede the targeted independent resource-risk review.

Owner-timing exact core58840d5 and separate operator
10b805a3cf0984ec97a601fcd77e2813914fe4166e482b1e2190555eeec70bcd are frozen next.
Oldcoreaceb804/oldc0operator/gate818250 remain untouched and unused. New snapshot requires
allow_deferred_future_cache_headroom in its fresh receipt and reports future full allocation
UNCONFIRMED while admitting only configured current metadata +20GB; ceiling still133GB.
Actual resource-function controls prove current-write success below future allocation and
fail floor/ceiling/historical-policy cases. Scopedmakecheck77tests11.46s, directanalysis17tests
4.80s, final33tests6.07s/Ruff320/realsecret scanPASS; core259tests previouslyPASS. No native/model
v2 action. Return sole isolated writer to existing reviewer for only new owner timing risks/
exact rebind; no repeated full actualfailure/projection review or new owner choice.

## 2026-11-06: minimal owner-timing review finds stale local-admission token

Original independent Sol/high reviewer context covers clean5d3e325..750eaf8, core58840d5;
[distinct minimal timing review](2026-11-06-review-deferred-cache-timing.md). Owner ADR-0043
accepted; no pending owner choice. New current-write/floor/ceiling/default and native-policy
controls pass18selected tests11.77seconds. No unchanged raw9failure/projection/Torch-panel
repeat, main/remote/model/native/data action or reviewer code change.

**FIX-BEFORE-USE:** deferred direct analysis accepts persistent local_phase_started without
fresh full-allocation measurement. Independent actualconsumer with stale token creates a
scratch intent at40GBfree versus152GBrequired, then stops by sentinel before model/data.
Share fresh full-cache helper at coordinator AND direct-consumer intent, add stale-token/lowdf
actual-path regression/positive control, then minimal risk recheck/source/operator rebind.
No deferred-policy gate issued, old exact source gate not reused. Owner timing itself needs
no new permission; original9000scope/no-third/post-native actual bridge gates remain.

Final record-only scoped offline make check PASS: Ruff320files/14config-repository tests
in0.45seconds with real.env-value scan; diff check clean. Commit three records and return
clean isolated sole write ownership; no new gate or execution release.

## 2026-11-06: timing T1 repaired before use

Reviewer27c7424 returns isolatedclean/soleownership with one stale-token risk. Root adds a
shared fresh full-headroom measurement used by coordinator AND direct registered consumer
immediately before local intent. Historical token no longer substitutes for df/inventory.
Actual-consumer stale-token/40GBnegative,200GBpositive and historical-mode controls stop
before any data/model call. Scopedmakecheck68tests9.32s/Ruff320/actual.envscanPASS. No nativev2
or measured nexttraining. Core/operator exact rebind follows; no newowner/fullreview needed.

T1 exact repaired core8fe2be7 now binds operator
1c05d0fa6ece3e9e3b22350e2f2c10b471a2d1c3fdf553c2ef7a7e0cd1dce1f8.
Fresh shared measurement covers both entry points; stale token/lowdfnegative, sufficientspace
and historical controls pass. Finalbindingmakecheck33tests6.87s/Ruff320/real.envscanPASS;
no numerical training/9000cap/owner timing change and no v2execution. Return sole isolated
ownership for minimal T1changed-risk/exact-rebind check, not completedfullreview repetition.

## 2026-11-06: T1 fresh late-allocation guard passes exact owner-timing rebind

Original independent Sol/high context checks clean27c7424..0e064c1/core8fe2be7;
[distinct minimal PASS](2026-11-06-review-deferred-cache-timing-pass.md). Common real helper
freshly validates inventory/df/full remaining133GBallocation+20GB before coordinator AND
deferred direct-consumer local intent, regardless of old token. Independent21selected tests
PASS11.30seconds including stale-token negative/sufficient-space/historical controls and
native current-write/floor/ceiling policy; direct helper boundary/invalid-inventory probes
also pass. T1 resolved; no unchanged raw9/projection/Torch/full direction repeat.

**PASS exact core8fe2be7/operator1c05d0fa/recoveryconfig89259999**, bound by new
results/v2/preuse-review-v2-deferred-cache.json. Owner ADR-0043 timing already accepted:
current bounded writes+20GB/133GBcap now, future full allocation UNCONFIRMED until fresh late
guard. No cleanup presumed or performed. Old source/operator/gates preserved, not reused.
Native-only/startup-resumption/deferred-policy permissions true, future-source false;
unchanged9000seconds/35GB/400h/64h/no-third/no-numerical-rerun. Fresh actual execution guards
still mandatory; post-native actual result/resource/retention/concrete bridge review retained.
No owner question/full/Astra/review-of-review. Gate/checks/commit follow, then clean sole
isolated ownership returns to root. No reviewer model/native/remote/main/code action.

Final staged record/gate offline make check PASS: Ruff320files/14config-repository tests
in0.52seconds with real.env-value scan including new JSON/records. Actual operator source_check
accepts issued exact gate and314runtime files; policy/no-future/no-third/9000flags and hashed
gate mount match. New deferred-cache receipt SHA256
`e7e07136f28991983f66ef7eaf640ee6b6917f103fb1101bc82a552b9a0d9907`.
Diff check clean, STATUS34lines. Commit records/gate only and return clean sole ownership;
actual native/resource success and later bridge remain unpresumed.

## 2026-11-06: exact v2 native procedure started after all pre-use guards

Reviewer cf01c39 passes exactcore8fe2be7/operator1c05d0fa under acceptedADR0043 and fixedT1;
new gate e7e07136... retains native-only/startup-only/no-third/post-nativebridge requirements.
Root invokes exactversioned deferred operator. Actual prior exit1/up0/absence/hashes, complete
source/archive/gate/platform, current metadata+20GB/133GB, RAM/S3 and entire remote/time forecast
pass before prepare andagainbeforeintent. No new flush needed. Future full-cache headroom is
explicitly unconfirmed, perowner timing decision; no cleanup/fakecapacity is reported.

Newrun durable-recovery-seed1000-startup-resume1-exp039 submitted once2026-11-06T08:19UTC,
operator returns0 and actual model-loading progress is observed. This is the first executed
native numerical procedure; oldv1known pre-model STOP/intent/charges remain. Current original
9000budget includesprior600/newcontrol120/native7920/cleanup60/sharedfetch300, no reset or
newfrom-base retry. Launch/realpreflight packet results/v2/launch-v2.json preserves values.
No parity/I/O/capability/W/effect result presumed. Source remains immutable while running.

Next: ended-success/absence, exact bounded proof fetch/check, actual-native/resource/retention/
concretebridge independent review, then next owner-authorized blockedseed0ifallgatespass.
Rootsolewriter; no owner input pending. Mainoldsource/hold and original admittedendpoint kept.

## 2026-11-06: actual native v2 admitted; concrete source bridge frozen for review

Root observes exit0/up0/wrapper0 and invokes the exact reviewed fetch-check ONCE. Its78.957
seconds fit shared300deadline and original9000scope; all30small proof/host files persist.
Native-result-v2.json records exact legacy/continuous/resume equality in both conditions,
full-state size, actual checkpoint/restore/event IO, raw journal rollback/replay identity,
healthy host/noOOM and canonical retention with managed payload absence. Two synthetic rows,
one excludedseed1000, no effect/packed-throughput/statisticalCI claim. V1 STOP stays immutable.

Bridge-request-v2.json binds exact legacy admission/sourcecontract/config, actualnativeadmission,
all six legacy/native extra inventory paths and unchanged source8fe2be7. Proposed conservative
charges include prior600reserved seconds plus actual resident/full original control120/fetch300 reservations and full2local
engineering hours. Shared package family/remaining-storage functions pass actual projections;
full future local-cache headroom explicitly UNCONFIRMED under acceptedADR0043. Main remains
old source/held; no upgrade/newscientificjob. No owner input pending. Root freezes docs/result
packet, checks and commits, then existing independent Sol/high reviewer receives sole isolated
ownership for actual result/resource/retention and concrete future-source gate. No unchanged
full/design/Astra review or new native execution. Next exact PASS enables next blockedseed0.

Actual-result packet self-check fullmakecheckPASS: Ruff320files/1260tests127.63seconds,
33skipped due isolated optional local artifacts/environment. Separate actualmain.env-value
scan over all committable isolated files PASS, values withheld. Diff clean. Source/config
remain exact8fe2be7; freeze packet and return isolated sole writer to independent reviewer.


## 2026-11-06: independent actual native result and exact bridge PASS

Original independent Sol/high context reviews actual packet at clean7a2bf02;
[distinct actual-result/bridge record](2026-11-06-review-exp039-result-source-bridge.md).
All30raw local hashes/21proof files and saved summary/admission reproduce. Fresh authorized
read-only8canonical SHA/hardlink/state-absence/retained-size inspection lets exact admit_native
reproduce the admission. Actual journals/host/identity pass; no model/native rerun or cleanup.
Scratch-only actual upgrade preserves real old ledger jobs/attempts/admissions and reproduces
charge/source mapping, nextblocked0, IO/family/storage/current-local admission. Main untouched.

**PASS actual engineering result and exact source bridge**, bound by
EXP-039/results/v2/source-bridge-review-v2.json: source8fe2be7/native-summaryec42a4d0/actual
admissione81549d6, exact0.5893097420352408Spark +2local charge arguments, six retained extras.
No source/code/config/numerical change. Actual canonical/state/IO and resource projections
are engineering evidence; future packed throughput/full-cache headroom remain unconfirmed.
Root merges exact source/preserves both histories, integration/source checks, then exclusive
locked upgrade with exact gate/summary/charges and fresh normal admission before already-
authorized blockedseed0. Only exact owner hold clears; old coordinator never restarted.
Old attempts/charges/results/full caches and all scientific/capability/final-result gates
remain. No owner question/full/Astra/review-of-review/native repeat. Final record checks and
commit/clean handback follow; reviewer never changes main ledger/runtime or performs upgrade.

Final staged gate/record offline make check PASS: Ruff320files/14config-repository tests
in0.42seconds with real.env-value scan over staged new gate/records. Exact gate/request/
admission-digest/charge binding PASS; gate SHA256
`c7899b6d686629dab249157e923762bbc7ce6bd62717112bf7b7675a76ab8afb`.
Diff check clean. Commit records/gate and return clean sole isolated ownership; actual main
upgrade/next training remain root actions under the exact reviewed gate and fresh guards.

## 2026-11-06: reviewed source merged at held free boundary

Independent actual-result/bridge reviewer returns clean69b4e85 with explicit future-source
PASS gatec7899b6d. Root integrates feat/spark-durable-recovery into main after clean d6969eb.
Only STATUS/REGISTRY/batch log conflict: use latest reviewed status/registry and retain both
complete log continuations, omitting only exact duplicate complete sections. No runtime,
config, source archive or immutable Result conflict/change. All314execution/config files
match exact8fe2be7; actualgateSHA/permissions/source verified. Main ledger still old/held until
integration checks pass and explicit upgrade underlock with exact approved charge arguments.
No coordinator/model launch occurs from merge. Root solewriter; next blockedseed0 remains
owner-authorized, fresh runtime/resource/S3/guardedflush gates mandatory before submission.

Integrated main fullmakecheckPASS: Ruff320files/1293tests122.35seconds, no skips; actual.env scan
included. Runtime314files remains byte-identical8fe2be7. Commit merge before explicit upgrade.

## 2026-11-06: actual durable upgrade applied; blockedseed0 training active

After integrated main1293testPASS/commitdf57b4d, root invokes exact reviewed upgrade CLI under
existinglock, gatec7899b6d, actualnative summary, recoveryconfigdurable-recovery, +2localhours,
+.5893097420352408Sparkhours. Actualledger phase ready/stopcleared; only oldtrainopen0admitted,
producer4a preserved and future8fe assigned. No oldattempt/admission/charge/retry reset.

Root reserves exclusive coordinator-v4intent, verifies held-boundary rollout/sourcegate, starts
one detached caffeinate/uv controller PID46475 at09:12UTC. Startintent/PID/log persisted under
artifacts/EXP-038. Normal fresh source/platform/S3/currentlocal20GB/133GB/remote200GB/allfamily/
nativeIO admission passes; RAM sufficient, no additional flush. Actual blocked-seed0-exp038
container up, resident watchdog/host samples healthy, OOM0. First optimizer update confirmed;
technical immutable results/durable-blocked-seed0-launch-v1.json and public launch receipts
preserve actual observation without W/loss/effect inference. Initial managedstate0 is recorded
but not allowed as another from-base retry; first usable nonzero31, latesttwoquarterstates,
maximum rollback31updates. Full canonical/historical evidence retained.

Runtime/source/config unchanged after gate. No new design/scientific rule/native rerun or
owner question; fullfuturecacheheadroom remains UNCONFIRMED under adoptedADR0043, fresh local
entryguard mandatory. Continuation: monitor existingintent/singlev4; on disconnect poll after
accessreturns, neverduplicate/aborthealthytrainer. Continue registered eightpair family/caps
within finite limits, then freshcacheallocation/localprocedure and independent finalresultgate.
Disposition continue; batch scientific result not yet complete. Root solewriter.

Final runtime-rollout documentation/receipt self-check PASS: makecheckRuff320files and14scoped
config/repository tests including actual.env scan; full1293integration tests already passed
on unchanged runtime. Diff clean; commit finaltechnicalhandoff, retain one livecontroller.

## 2026-11-06: healthy training survives outage; local monitoring reconnected

Status request: root reads currentSTATUS/batch and clean dc0935e tree. Actual ledger is
paused-disconnected, with no stop/pendingstop/flush and the same activeblockedseed0. Fresh
Spark poll shows trainer up/noexit/noOOM, progressing with fullstatecheckpoint30. Old local
coordinator-v4/PID46475 is absent; actual healthy trainer survived the Mac transport outage.
Under exclusive coordinator lock root verifies exactsource8fe2be7, unchanged activeintent,
healthy freshpoll and clearstopstate, reserves exclusivev5intent, then starts one monitoring
loop PID52518. No remote submission/newsegment/retry/reset/flush occurs. V5 clears historical
unreachable_since through ordinary successfulpoll; phase label may remain historically
paused-disconnected while fresh observations/activePID prove current monitoring. Existing
logical attempt remains the onlyblocked0attempt. Technical snapshot monitor-reconnect-v1.json
pins observations/progress/checkpoint and local restart receipt, not a scientific result.

Cadence documentation correction: earlier prospective launchreceipt/STATUS claimed first31.
Actual frozen packagecheckpoint_steps for two122updateepochs returns30,61,92,122,152,183,214
and final244. Firstcheckpoint30 exists; maximum gap/rollback31 remains correct. Fix current
STATUS/README, retain immutable earlierlaunchreceipt and historicalrecords with this explicit
correction. No code/config/schedule/recipe/scientificdecision/result change or newreview needed
for monitoring/editorial update (AGENTS§5). Full caches and unchangedfinite envelope retained.
Dispositioncontinue: singlev5 polls existingrun, nextjobs remain alreadyauthorized after normal
gates; no owner action. Scopedrecord/config/actual.env check andcommit follow.

FinalselfcheckPASS: scopedmakecheckRuff320files/14config-repository tests including actual.env
scan; no runtimechange or newnumericalrisk, fullunchangedintegration1293testPASS retained.
Diffclean; commit monitoring/cadencehandoff and keep singlelivev5. No old Result rewritten.

## 2026-11-06: second transport pause; same healthy trainer and monitor reconnect

Root starts from clean d96323e, readsSTATUS/batch. Localv5 exits after transport loss at
13:11UTC; actualledger has no stop/pendingstop/flush, same singleblocked0attempt. Fresh15:14UTC
Spark poll proves trainerup/noexit/noOOM,89/244updates and fullcheckpoint61. No model restart,
newsegment or training pause observed; initialopen0 remains the sole admitted endpoint.
Under existinglock root verifies exactreviewedsource/activeintent and fresh healthyhost,
reserves exclusivev6intent and starts one localmonitor. V5 absent; newv6/PID/intent/log and
technical monitor-reconnect-v2.json retain observations/checkpoint/commands. No remote mutation,
flush/retry/source/scientificrule/Results change. Resident safety remains active; futurecache
headroom deferred only under ADR0043. Continue existingintent/finitefamily without owneraction.
Scoped editorial/record/config/actual.env check andcommit; no independentreview required for
routine monitoring. V6 successpoll/clearedoutage and singlePID verified before owner report.

SelfcheckPASS: Ruff320/14scoped config-repository tests including actual.env scan; diffclean.
V6PID55760 live, fresh15:15UTC observation, unreachable_since cleared, stop/pendingstopnull.
Commit status/technicalrecord; unchanged runtime1293integrationPASS remains applicable.

## 2026-11-06: owner cancels experiment; training and monitoring stopped

Owner explicitly requests stopping current experiment/training/monitoring and will supply a
new research direction. This supersedes previous autonomous continuation authorization.
Root begins cleanb364858, readsSTATUS/batch and existing stop/ownership code. Write exclusive
owner-stop intent, verify localv6process group against its saved receipt, then TERM that exact
monitor group. No unrelated process/container targeted. Under coordinatorlock persist owner
stop, disable localanalysis, phaseowner-stopped and pending exactownedremote stop before call.
Existing role-labelled stop_script stops only blocked-seed0-exp038. Fresh poll verifies up0,
wrapper0, exit137, kernelOOM unchanged0 and resident watchdog end/cleanedtrue. Local monitor
absent. No new submission/recovery/flush, no artifact deletion/retirement or scientific run.

Small stop/host metadata remain under artifacts/EXP-038/owner-stop-20261106T172312Z, hash-pinned
by results/owner-stop-v1.json. Saved host endpoints/coverage/platform checked with existing
check_host(require_success=False); this verifies stopped infrastructure, not training admission.
Close physical attempt at actual17:24:21UTC/exit137/admittedfalse with explicit owner-cancel
note; freeze actual costs without resetting earlierattempts/admissions/charges. Last completed
blocked0update121; full generations61/92 preserved, no final blocked0endpoint. Complete open0
remains admitted. These are technical counters, not effect estimates/CI or a scientific branch.

Update EXP-038 README/REGISTRY to abandoned by owner and STATUS to halt/await new direction.
Frozen scientific header/rules/Results stay unchanged except permitted Status line. No ADR
needed for administrative cancellation, no new design adopted or review-of-review requested.
Scopedmakecheck/actual.envscan/diffcheck andcommit complete stop archival. Next: await owner;
no restart, pending familyjob, W/inference/localanalysis or successor is authorized. Rootsole
writer; dispositionowner-stopped, previous batch no longer active scientific work.

Stop archival selfcheckPASS: Ruff320files/14scoped config-repository tests including actual.env
scan; STATUS33lines, diffclean. No numerical source/config change; prior1293test integration
coverage remains applicable. Commit owner stop/technical evidence and leave clean halted tree.
