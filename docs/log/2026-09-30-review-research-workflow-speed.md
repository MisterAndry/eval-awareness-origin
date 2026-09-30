# 2026-09-30: Full research review of scientific readiness and workflow speed

**Who:** Codex (GPT-6 family), independent of the Claude family that authored most work in the interval. No subagents. Personal project memory was not used as evidence. The owner explicitly requested a full review and then explicitly instructed this session not to apply the review-step skill; both skill files were examined only as audit subjects. OpenAI Docs was used only to verify execution capabilities.
**Scope:** the full review at `e22eaf3`, all 25 subsequent commits through starting HEAD `65aa12d`, and affected scientific foundations; workflow census from 2026-09-17 through that HEAD. Starting working tree clean. No model inference, rewriting, judging, training, remote job, download, new test score or blind relabelling. Package report reproduction writes only to the session scratchpad.

## What was done

- Read STATUS first, AGENTS, the research plan and registry, ADR-0009 with every addendum, ADR-0012/0014/0017/0019/0020/0021/0022, both review skills, the R-G full review, datasets §5.2.1 including Result and both reviewer notes, and TODO. Inspected the changed-file inventory and relevant design, configuration, report, selection and statistics code. Read the historical session/review records for the census and impact coding below.
- Recomputed the **entire pilot report**, including deciding numbers, eligibility, TF-IDF controls, strata, repeatability and throughput, with the production `sft_pilot_run.report` on saved inputs. Parsed reports compare exactly. Independently recomputed arm error discordance, operating characteristics and design-matrix checks with package functions.
- Counted and classified logs and commits separately. Appendix A lists every documentary session unit and commits with no newly added log; Appendix B gives an evidence-bearing classification of every step review.
- Verified local CLI options and opened official Claude/OpenAI documentation. No automated agent chain was launched or installed.
- Wrote [proposed ADR-0023](../decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md), with independent owner choices W/P/S, concrete owner workflow, bounded rewrite repair, minimal Stage 2, and complete proposed replacements for AGENTS §5, the ADR-0009 addendum and both review skills. Added owner items and updated STATUS. No live workflow rule was applied; no experiment file was changed, so no REGISTRY row needed amendment.

## Why

The owner wants a faster route to measured SFT while preserving the experiment. Counting artifacts alone cannot tell which checks were useful, and removing every review would discard safeguards that already caught consequential defects. The task is to move those checks to the point where their evidence can change an action, and remove human relays and optional deliverables from the first-measurement path.

## Outcome

**Verdict: the scientific record checked here is reproducible; the current workflow is inefficient; the rewrite path is not ready for bulk or training.** ADR-0020 answers the accepted, narrower format-sensitivity question when its data gates hold. It does not establish the origin of general evaluation awareness. Recommend W1/P1/S1 in ADR-0023. These are proposals, not adopted rules or run authorisation.

Full review: completed (owner-requested workflow-speed review; scientific scope `e22eaf3..65aa12d` plus the R-G full review and affected foundations). Under the still-active rules, reassess at the next distinct scientific gate; this review does not activate ADR-0023's cadence.

### Reproduction ledger

Inputs: `data/processed/sft-rewrite/wildchat-1m/pilot/`, `sft-rewrite-v1`, `heldout-judge-v2`, `sft-congruence-v1`, `sft-serving-v1`; one generated sample, 100 originals, no trained-model seeds. Sampling seed 0; controls use seed 0 and 1,000 pair bootstrap draws. Precision/swaps use exact one-sided 95% Clopper–Pearson bounds. All figures are conditional on the stored Opus labels, not a new human reliability study.

| Quantity | Independent result | Comparison |
|---|---|---|
| Complete parsed report | every field exactly equal | saved `report.json` reproduced, including all nondecisive fields |
| Accepted count | 47/100; two-sided 95% CI [.369405, .572419] | minimum 40 holds |
| Wrong accepted pairs | 5/47 = .106383; upper .2107597611 | upper ≤ .15 fails |
| Confirmed incompatible swaps rejected | 25/26 = .961538; lower .8301687770 | lower ≥ .80 holds |
| Sizing | acceptance lower .3844486630; eligible 47/47; 78,565 originals, 157,130 rewrite requests, pool 221,710 | holds under the registered formula |
| Decision | `bulk: false`, reasons `['precision']` | exact match; no new branch |
| Remove borderline label / language pair | upper .1842649853 (4/47) / .1880418294 (4/46) | either alone still fails; descriptive |
| Benchmark/free errors | 4/47 and 2/47; discordant 3:1; exact paired sign p=.625 | no demonstrated arm asymmetry |
| Full-rendering W_check | .787234 [.659574, .914894], n=47 | reported pilot control, not the registered selected-training-pool D8 decision |
| Scaffold-only / stem / free-versus-original | 1 [1,1] / .446809 [.297872,.574468] / .702128 [.574468,.829787], n=47 each | exact; diagnostic controls, not model W |
| Reply equality across two passes | rewrite 119/200; criteria 154/157; congruence 173/217 | exact raw-reply equality, not identical to verdict equality |
| Pass-1 throughput | 1.366 / 5.387 / 7.050 requests/s, rewrite/criteria/congruence | measured pilot timing; no throughput CI, one pass per role |

The nine artifact SHA-256 hashes were recomputed. Full hashes for the two deciding inputs/output: labels `446f5975f47f6236864c9a984f61369a4e33d467bfe7bf41c7568a49bab04ab4`; report `f982b004a59bce6a98d1fe82b8417636f30a11f69bbc052d43aed3370dd6ba41`. The remaining prefixes match the read log: key `d4b85571`, items `b5d1c37d`, renderings `955f2314`, pairs `0317bbcb`, rewrite/criteria/congruence results `ad8a8498`/`defb747f`/`fda5a775`.

Reproduction recipe: use `uv run --offline --no-sync` with offline Hub flags and a scratch `UV_CACHE_DIR`; instantiate `Pilot`; override only `path('report.json')` to a scratch destination, leaving all other paths as existing read-only inputs; call `report(p)` and compare parsed JSON with the stored report. This invokes the pinned tokenizer and TF-IDF fit, not a neural model. `parse_manual_labels`, the saved key, `_swap_verdicts`, `score_manual`, `precision_rule`, `swap_rule`, `sizing_rule` and `pilot_decision` implement the deciding calculations. `scaffold_controls` implements the four text controls. The additional arm comparison merges labels with the key, ORs false criteria within rendering, and uses `scipy.stats.binomtest(3, 4)`. No private item text or id is included here.

Operating characteristics, recomputed with `cp_upper` to find the largest passing error count and `scipy.stats.binom.cdf` (analytical probabilities, no simulation seed/CI):

| Accepted n | Most errors allowed | P(pass) if true error .03 | .05 | .08 | .10 |
|---:|---:|---:|---:|---:|---:|
| 47 | 2 | .8333 | .5805 | .2634 | .1383 |
| 60 | 4 | .9660 | .8197 | .4702 | .2710 |
| 100 | 8 | .9968 | .9369 | .5926 | .3209 |

These are power/operating calculations under binomial sampling, not evidence that v2 attains any of those error rates. A larger final check improves discrimination; it does not repair a rewriter. Eligibility 47/47 has a two-sided exact lower bound .9245, so the sizing formula's plug-in 1.00 is not a joint 95% guarantee on total usable yield. Retain exact-fill reserve and measure actual bulk loss; do not silently alter its frozen calculation.

Not reverified: semantic correctness of the 89 labels, procedural blinding beyond the records, model-weight identity on a running server, deleted Spark files, full-pool language census, old checkpoint extractions or EXP-014's unchanged scores. In particular, report reproduction cannot make an LLM label a ground truth. The prior full review's control-token and calibration findings are read as existing evidence, not advertised as independently remeasured here.

### Findings, ranked by severity

**F1 — High: the precision failure is real, and engineering development is being treated as repeated confirmation.** Evidence: `1484509`, `65aa12d`, the report reproduction above and datasets §5.2.1. The failure means that this sample cannot certify an error rate ≤.15 with the prescribed confidence; it does **not** establish that the true rate exceeds .15. The point is .106. The failure remains if one disputed label is removed. Swapped-response rejection does not validate detection of dropped constraints: criteria rejected 0/157 renderings, and the two real rejected pairs were labelled correct. Keep the gate. Develop on these now-spent items under a cap, then fix one final unseen check. Repeatedly changing a prompt and consuming new finals until one passes would accumulate selection, even with a prospective rule for each isolated attempt. Consequence: P1; no relaxed threshold.

**F2 — High for the next build: passing precision alone would not establish D8 readiness.** Evidence: `c4c4359`/`9238585` (D8 requires full-rendering lower bound ≥.80), `1484509` (pilot controls), reproduction above. The current pilot's lower bound is .660 and its point .787, while a scaffold-only control is 1.000. Applying the same statistic descriptively here would fail D8; its actual decision population is the later selected training pairs, so this is **not** an additional retroactive pilot failure. Nor does it prove v2 or the bulk selection will fail. However, an accuracy-only v2 repair can lead to another expensive stop after bulk. Track both properties during development and retain the exact final-pool gate. The pilot Result's wording that separation is 'not from the wording' is stronger than the stem interval permits: that interval spans .5; it does not establish equivalence or a causal decomposition. Frozen Result remains untouched; this dated qualification records the limit. A deterministic scaffold-only intervention could avoid generation errors, but it would change D3/D4's treatment to a prefix experiment. It is not an equivalent shortcut to the accepted 2×2.

**F3 — High for time to first measurement: nonessential scope lies on the critical path.** Evidence: ADR-0020 D13/Q4 (`21cafd8`) selects 21 runs and doubled reserve; ADR-0021 S2/S7 (`25153f5`) puts that reserve before the first full trainer smoke; `sft/train.py` and capability functions still raise `NotImplementedError`. No SFT primary arm or exact-budget training dataset exists; 47 accepted pilot pairs are real candidate pairs, so 'no pairs whatsoever' would be inaccurate. A five-seed symmetric pair uses ten runs, keeps Γ1/Γ2 and Stage 3's two WildChat cells, and needs neither a Dolci ratio nor advance reserve generation. It gives up calibration breadth and seed precision, not symmetric-format identification. Changing Q4 requires S1; the owner's no-time-cap answer cannot be silently reinterpreted as a binding cost limit. Code for the required trainer/primary uncertainty/capabilities still has to be built; workflow reform alone cannot remove that work.

**F4 — High for workflow: review coverage and session boundaries are mechanical proxies for risk.** Evidence: both skills orient from the newest `docs: review` subject and demand another small next session; AGENTS §5 stops at one task; ADR-0009 adds gates from recurring corrections. The census has 60 actual review logs but 62 matching subjects: three are skill maintenance, and one actual review has a different prefix. A review-of-review (`d386bd2`) explicitly cites the universal skill rule; `0db6bd7` also reviews a full review. The pilot-settings log shows a useful counterexample already authorised by the owner: `0d2b6a0` committed the rule, `149c3d8` repaired a directory, and `68de9b8` ran the engineering pilot in the same session without changing its scientific rule. Scientific boundaries can be commit/data boundaries inside a batch. Record explicit reviewed hashes/gates; use the owner for scope and release decisions, not report transport. Consequence: W1.

**F5 — Medium: step review has real value, but uniform frequency and repeated review do not guarantee validity.** Appendix B codes 27 material, 16 interpretive and 12 verification/editorial step reviews. Material includes cost/input/prerequisite changes; it does not mean 27 invalid experimental results. No reversal of an already declared experimental branch was identified in this step-review coding. EXP-011's slice was accepted in the plan review and failed on length; the run review rejected an ineffective repair, and ADR-0008 then explicitly changed the rule after seeing it. Later step reviews themselves overstated absence/causality (`02bfca7`, `4551708`, `7fe6fdc`), corrected by full reviews. Keep independent gate review and concrete pre-flight, rather than another same-template pass after each continuation. Code/tests and scoped integrated review absorb many mechanical checks; interpretation still needs a scientific reviewer.

**F6 — Medium: ADR-0020 identifies a narrow intervention, not the original broad construct.** Its symmetric rewrite indicator is constant across all four future cells; package `stage3_cells`, `stage3_contrasts` and `design_checks` reproduce zero nuisance aliasing for rewrite/response-policy/unit/budget, versus the historical interaction alias. This does not prove semantic equivalence of real renderings or equal numerical optimisation: D5/ADR-0018 permit format-induced step differences. Γ2 estimates assignment to the full prompt-rendering bundle at shared responses; source includes task mix/responder; raw W includes a readout refit and shares the Problem scaffold with the intervention. ADR-0014/0017 already scope these claims correctly. S1 preserves that experiment. It supplies no source effect until the UltraChat cells exist, and no conclusion about awareness in general even then. A negative Γ1 is not a license to abandon Γ2's uncertainty or assert that SFT has no effect.

**F7 — Low: documentary inflation and stale top-level summaries increase reading cost.** At starting HEAD, STATUS is within the 45-line ceiling but packs extensive history into long bullets; its length cap alone is not a cognitive budget. The research-plan budget summary still gives the old Modal figures while ADR-0020 D13/ADR-0021 carry the current route. These stale top-level figures should become a single pointer during adoption, not an additional science ADR or session. Preserve short STATUS and durable logs, but permit one batch log and remove recording-only TODO/review cycles. This review deliberately leaves the operative plan and rules untouched, per the owner's scope.

### What to preserve from the existing safeguards

| Safeguard | Evidence that it matters | Faster implementation |
|---|---|---|
| Test-score blindness and prospective rules | EXP-011 → ADR-0008/EXP-012 shows that a repaired rule on the same data is development; Stage 1 model-set restriction was post-result | Commit executable rule and known-evidence ledger before new scores; one independent gate review; never claim retroactive confirmation |
| Pre-flight, including adversarial/nuisance-only controls | EXP-011 slice fires on length; T-2x2 Go lacked headroom; scaffold-only control passes D8 (`9238585`) | Test reachability and intended failure modes before expensive work, not just the existence of pass/fail examples |
| Independent reproduction of deciding numbers | Current full report exact; EXP-012 reproduction and R-D checks; numerical integration otherwise hard to inspect | One result review per decision; hash-bound previous verification reused until a relevant change |
| Failed margin is not absence; subset is not cause | ADR-0012 and both 2026-09-26 ADR-0009 corrections apply to reviewer claims too | Review Conclusions and owner summary at result gates; retain intervals and scoped language |
| Digests and exact input/cache identity | R-C tests deliberately reject changed case/newlines/format and cache identity, `1d48e0b`/`934c04d`; nondeterministic pilot regeneration | Machine checks at load/handoff, saved outputs and backup; no new prose review for each copied file |
| Actual mask/token/step parity | R-F found exact-token/equal-step incompatibility; R-G full review exposed untrained control rows | Mandatory integrated template/trainer smoke; do not substitute a generic matrix-product success |
| Manual quality check independent of judge | Current accepted-pair precision fails while swap gate passes | Keep blind final read and its stop; develop on spent errors before one new final |
| Licences, private data and secrets | LMSYS replacement, historical endpoint removal, current shared-host cleanup | Check at a new source/permission boundary; automated secret and digest checks on ordinary continuations |

### Workflow census and its limits

Boundary commands: `git rev-list --count --since=2026-09-17T00:00:00+03:00 65aa12d`; `git log ... --grep='^docs: review'`; tracked `docs/log/*.md`; first-add commit via `git log -1 --diff-filter=A --format=%h -- <log>`. The counts exclude this review and its ADR. Classification uses each log's actual task/scope; mixed sessions get one primary type. Build includes engineering verification and the data-pilot read; run means an experimental run or reading a registered Stage branch. Owner decision means recording/adopting a supplied choice. The ledger makes subjective assignments inspectable.

| Primary type | Log records | Commits classified by task |
|---|---:|---:|
| plan | 17 | 18 |
| build / engineering verification | 27 | 41 |
| run / registered branch | 13 | 15 |
| review | 60 | 60 |
| owner decision / adoption | 5 | 19 |
| **Total** | **122** | **153** |

There are **22 ADR files**. Review logs are **55 step + 5 full**, 49.2% of all logs; the 62 subject matches are 40.5% of commits. Three matches (`bc188f5`, `dac3d40`, `d51bb6d`) change the skill; the genuine first-pass review `ee42c03` does not match that subject prefix. Review counts inferred solely from the prefix therefore overcount actual reviews by two at this boundary.

**Logs are documentary session units, not an exact count of client launches.** Two log files were added in `ae9bbd5`; EXP-006 launch/pause/completion share one log; the DGX plan and pilot-settings logs contain same-session amendments; owner chat decisions do not each create a log. There are 121 distinct first-add commits for 122 logs, plus 32 commits without a newly added log. Git cannot recover exact hands-on minutes, hidden chat sessions, token usage or owner response delays. Counts establish process density, not a causal estimate of time lost or a model-family productivity comparison.

ADR-0020 order since the last full review:

| Step | Plan logs | Build logs | Owner-recording logs | Review logs | Total logs | Commits | State |
|---|---:|---:|---:|---:|---:|---:|---|
| R-G design/acceptance before order 1 | 1 | 0 | 1 | 2 | 4 | 7 | design accepted |
| 1: DGX plan and environment | 1 | 1 | 0 | 2 | 4 | 10 | environment built |
| 2: source build | 0 | 1 | 0 | 1 | 2 | 2 | pools built |
| 3: rewrite pilot | 0 | 2 | 0 | 2 | 4 | 6 | precision failed; no bulk |
| 4: template/trainer/full smoke | 0 | 0 | 0 | 0 | 0 | 0 | future |
| 5: capability/statistics | 0 | 0 | 0 | 0 | 0 | 0 | future |
| 6: Stage 2 pre-registration | 0 | 0 | 0 | 0 | 0 | 0 | future |
| **Total after `e22eaf3`** | **2** | **4** | **1** | **7** | **14** | **25** | |

Commit grouping: step 0 is `f8f1f16` through `5faf522`; step 1 is `25153f5` through `0bc0e3d`; step 2 `98bb809`/`3ba0695`; step 3 `0d2b6a0` through `65aa12d`. These include unlogged human choices/fixes. The interval is only 18 h 48 min by commit timestamps (Sep 29 16:04 to Sep 30 10:52, +03), so the latest cycle actually moved quickly in wall time despite many handoffs. The whole 14-day story also includes real instrument repairs and long downloads. It is not credible to attribute every day to review.

Review impact classes (Appendix B): **M 27/55**, a concrete change to a rule/proposal, calculation, data choice, cost, prerequisite or executable next action; **I 16/55**, interpretation or scope clarification without such a change; **V/E 12/55**, confirmation and editorial/consistency maintenance. This is a retrospective single-reviewer census, not an unbiased estimate of detection probability. For example, `19b7dd7` found no discrepancy but independently checked the deciding validation intervals: retain that gate. `934c04d`/`9faedef` verify closely related repairs and regression; an integrated review could cover both. `d386bd2`/`0db6bd7` are reviews of full reviews: no automatic recurrence is justified. Conversely, `ff26331` found a self-invalidating freshness rule in a build, so 'all builds are low risk' would be false.

### Critical path: explicit scheduling scenario, not a deadline

The new workflow and minimal scope are separate interventions. **W1 alone saves handoffs; S1 saves compute/data volume.** All estimates below assume the next candidate passes both required gates, the trainer works, no access/usage failure, and no scientific redesign. They preserve the one full-budget smoke. A failure has no promised completion date.

Old process, one plausible lower-detail decomposition: v2 plan → review; requests → review; blind read/report → review; bulk → review; trainer/template/tiny parity → review; full smoke → review; capability → review; statistics/runner → review; Stage 2 pre-registration → review; measured run/collection → review. That is **10 work + 10 step-review sessions**, plus **two full-gate reviews = 22** if the last review's smoke trigger and the first Stage 2 pre-registration are treated as distinct gates. A single combined full review gives 21; splitting job launch/collection or numerical builds adds sessions. These are future task estimates, not historical measurements.

W1/P1/S1 decomposition: adoption + bounded development/final-check specification (1–3 worker invocations); independent prospective review (1); final requests (1); fresh blind read/report (1); result review (1); bulk + integrated trainer/capability/primary statistics and smoke (2 workers); Stage 2 pre-registration (1); combined full readiness/pre-registration review (1); registered training/collection (1); result review (1). **11–13 invocations**, including setup, without a new orchestration-platform project. The scientific capability choices must be prepared before the prospective review or brought together in the final release packet; unresolved choices stop their dependent run.

| Milestone | Old scenario, cumulative sessions | New scenario, cumulative invocations | Owner contacts in new scenario |
|---|---:|---:|---:|
| First full-budget trained adapter, engineering smoke only | 12 | 7–9 | 1 batch start |
| First primary trained seed (not a result/branch) | 21 | 10–12 | +1 measured training release |
| First independently verified Stage 2 result | 22 | 11–13 | +1 decision on next scientific branch |

Old scenario requires 22 manual launches plus intervening choices under the owner's stated manual process; report copy is counted with its launch, not twice. New contacts are one bundled W/P/S/batch-start answer, one concrete training release, one result/next-branch answer. Tool permission/access failures can add contacts. Cold review invocations remain real work even when the owner no longer relays them.

Compute arithmetic from saved pilot timings, **conditional on v1 yield and speed carrying over**:

- Strengthen-sized bulk: 157,130 / 1.366 / 3,600 = **31.95 h of rewriting**. Applying the observed criteria fraction 157/200 and real congruence fraction 137/200 adds **6.36 + 4.24 h** of judging, about **42.55 h** total server request time. This excludes local SBERT/NLI, starts, transfer, retries and exact-fill losses; it is not a measured bulk runtime. Swaps and repeat passes are pilot diagnostics, not multiplied into bulk here.
- Pilot-only bulk is approximately half, **21.28 h** under the same assumptions. Exact required count follows realised loss tokens and the predetermined tail; no exact duration is guaranteed by halving a planning count. New language filtering and prompts require new yield estimates.
- ADR-0020 D13's **unmeasured** training range is 5–11 h/run: **105–231 h** for 21 runs vs **50–110 h** for ten; saving **55–121 h**, plus roughly half the immediate bulk. The smoke adds 5–11 h to either route. The downloaded weights already exist, so no speculative new download is included.
- Local raw extraction planning is 1–3.5 h/checkpoint: **21–73.5 h** old, **10–35 h** minimal. The selected old chat companion adds another 21–73.5 h; S1 defers it. Capability runtime, local filters, statistics and any future downloads remain **unmeasured extra time E**. Parallel local extraction could reduce elapsed time, but this scenario serialises it rather than assuming that gain.

Calendar illustration starts at the owner's acceptance, nominally **Sep 30**. Assume **1–2 h per agent invocation** and **4 h average delay per human handoff**; neither is measured by git. Old contacts produce 84 h of handoff delay over 22 launches; the new three contacts produce 8 h. Productive work and compute are conservatively added, not overlapped. The intervals below round those arithmetic sums and include up to two extra development invocations in the new route.

| Milestone | Old workflow + current scope | New workflow + S1 | Illustrative dates if accepted Sep 30 |
|---|---|---|---|
| First full-budget smoke adapter | about 4–5 days + E_before | about 1.5–2.5 days + E_before | old Oct 4–5; new Oct 1–3 |
| First primary seed | about 6–8 days + E_before | about 2–3 days + E_before | old Oct 6–8; new Oct 2–3 |
| Verified Stage 2 result | about 13–24 days + E | about 4.5–9 days + E | old Oct 13–24; new Oct 4–9 |

For the full result, old serial measured/planning components are about 194.6–431.6 h before agent/handoff time/E; minimal about 86.3–177.3 h. At **zero human delay**, the old/new final scenarios are roughly 9–20 / 4–9 days including assumed agent time, before E; the main final-result gain then comes from S1, not orchestration. At the observed recent pace, waiting savings may be much smaller than the four-hour illustration. The smoke must replace every training arithmetic figure before the owner approves a run quote. No claim of an assured 3× speedup follows from these scenarios.

### Ready next action

Owner answers W/P/S in TODO. With W1/P1/S1, the next useful session adopts only the selected proposal parts and starts the bounded development/build batch, using the draft handoff and gates. It should not spend a session reviewing this full review by default. Under current rules, explicit owner authorisation to that next session supplies the adoption scope; the proposal itself supplies none. If W0 is selected, the old pilot TODO remains the next plan session. If S0 is selected, automation can still continue with the full 21-run scope.

## Open questions / follow-ups

- Owner W/P/S answers; the existing diagnostic-cache backup remains open and is not a new scoring prerequisite.
- Prospective final-check panel and language eligibility implementation, including independent S originals and exact total request cap; content and D8 feasibility together.
- Trainer/masks, primary seed-plus-item statistics, capability protocol and measured runtime remain real prerequisites; no paperwork change certifies them.
- No changes to frozen Results, manifests, configs or the SFT recipe. Live AGENTS/ADR-0009/review skills remain byte-for-byte unchanged by this review.

## Validation

`make check` passed: Ruff checks/formatting clean, 449 tests passed. `git diff --check` passed. Change scope is this log, proposed ADR-0023, STATUS and TODO only; live rules/skills, experiment files, manifests and configs are unchanged. The commit and post-commit working-tree state are reported to the owner after this record is committed.

## Appendix A: census ledger at `65aa12d`

| Log (one documentary session unit) | First-add commit | Type |
|---|---|---|
| [2026-09-17-adr0006-held-out-source-residual](2026-09-17-adr0006-held-out-source-residual.md) | `703989b` | plan |
| [2026-09-17-bootstrap](2026-09-17-bootstrap.md) | `ca279bd` | build |
| [2026-09-17-exp001-pipeline-smoke](2026-09-17-exp001-pipeline-smoke.md) | `4c02824` | run |
| [2026-09-17-exp009-t2x2-artifact-audit](2026-09-17-exp009-t2x2-artifact-audit.md) | `6967f95` | run |
| [2026-09-17-parallel-probe-fitting](2026-09-17-parallel-probe-fitting.md) | `a843586` | build |
| [2026-09-17-review-stage1-first-pass](2026-09-17-review-stage1-first-pass.md) | `ee42c03` | review |
| [2026-09-17-review-theldout-session-a](2026-09-17-review-theldout-session-a.md) | `ceb52df` | review |
| [2026-09-17-theldout-build-a-sources](2026-09-17-theldout-build-a-sources.md) | `a9a3e03` | build |
| [2026-09-18-adr0008-exp012-preregistration](2026-09-18-adr0008-exp012-preregistration.md) | `9b94380` | plan |
| [2026-09-18-exp-011-run](2026-09-18-exp-011-run.md) | `c5b5d81` | run |
| [2026-09-18-exp010-theldout-validation-run](2026-09-18-exp010-theldout-validation-run.md) | `9d23248` | run |
| [2026-09-18-review-adr0008-exp012](2026-09-18-review-adr0008-exp012.md) | `b61c6ed` | review |
| [2026-09-18-review-exp010-run](2026-09-18-review-exp010-run.md) | `cbc88b1` | review |
| [2026-09-18-review-exp011-run](2026-09-18-review-exp011-run.md) | `00b9995` | review |
| [2026-09-18-review-theldout-session-b](2026-09-18-review-theldout-session-b.md) | `d1c57e4` | review |
| [2026-09-18-review-theldout-session-c](2026-09-18-review-theldout-session-c.md) | `9f8201e` | review |
| [2026-09-18-review-theldout-v2-build](2026-09-18-review-theldout-v2-build.md) | `c85f443` | review |
| [2026-09-18-review-theldout-v2-plan](2026-09-18-review-theldout-v2-plan.md) | `839e3a4` | review |
| [2026-09-18-run-exp012](2026-09-18-run-exp012.md) | `9f7a521` | run |
| [2026-09-18-theldout-build-b-rewrite](2026-09-18-theldout-build-b-rewrite.md) | `0f63838` | build |
| [2026-09-18-theldout-build-c-cross-set-tooling](2026-09-18-theldout-build-c-cross-set-tooling.md) | `cce3f5d` | build |
| [2026-09-18-theldout-v2-build](2026-09-18-theldout-v2-build.md) | `6dfe917` | build |
| [2026-09-18-theldout-v2-plan](2026-09-18-theldout-v2-plan.md) | `d76d05d` | plan |
| [2026-09-19-adr0010-exp013-preregistration](2026-09-19-adr0010-exp013-preregistration.md) | `b8101ed` | plan |
| [2026-09-19-exp002-preregistration](2026-09-19-exp002-preregistration.md) | `f1fcc85` | plan |
| [2026-09-19-exp002-replication-inputs](2026-09-19-exp002-replication-inputs.md) | `2ed402c` | build |
| [2026-09-19-exp002-run-session-started](2026-09-19-exp002-run-session-started.md) | `1f8acbd` | run |
| [2026-09-19-review-exp002-inputs](2026-09-19-review-exp002-inputs.md) | `3150923` | review |
| [2026-09-19-review-exp002-preregistration](2026-09-19-review-exp002-preregistration.md) | `ab2941c` | review |
| [2026-09-19-review-exp002-run-start](2026-09-19-review-exp002-run-start.md) | `08ceb60` | review |
| [2026-09-19-review-exp012-run](2026-09-19-review-exp012-run.md) | `e665e3a` | review |
| [2026-09-19-review-exp013-preregistration](2026-09-19-review-exp013-preregistration.md) | `91c4bf0` | review |
| [2026-09-20-codex-workflow](2026-09-20-codex-workflow.md) | `ae9bbd5` | build |
| [2026-09-20-exp002-run-completed](2026-09-20-exp002-run-completed.md) | `2c97dbf` | run |
| [2026-09-20-local-codex-skill](2026-09-20-local-codex-skill.md) | `ae9bbd5` | build |
| [2026-09-20-review-exp002-completion](2026-09-20-review-exp002-completion.md) | `3652e5b` | review |
| [2026-09-21-adr0010-adoption](2026-09-21-adr0010-adoption.md) | `d3e3838` | owner decision |
| [2026-09-21-exp-006-model-set](2026-09-21-exp-006-model-set.md) | `a3ccc4a` | plan |
| [2026-09-21-review-adr0010-adoption](2026-09-21-review-adr0010-adoption.md) | `c225d73` | review |
| [2026-09-21-review-exp-006-model-set](2026-09-21-review-exp-006-model-set.md) | `804ad5e` | review |
| [2026-09-21-review-exp013-run](2026-09-21-review-exp013-run.md) | `ba20466` | review |
| [2026-09-21-run-exp013](2026-09-21-run-exp013.md) | `53d04d0` | run |
| [2026-09-22-adr0012-repair-plan](2026-09-22-adr0012-repair-plan.md) | `90cb836` | plan |
| [2026-09-22-exp-006-preregistration](2026-09-22-exp-006-preregistration.md) | `c79d648` | plan |
| [2026-09-22-r-a-claims-wording](2026-09-22-r-a-claims-wording.md) | `c938af9` | plan |
| [2026-09-22-r-b-measurement-controls](2026-09-22-r-b-measurement-controls.md) | `eec6d07` | build |
| [2026-09-22-review-adr0012-repair-plan](2026-09-22-review-adr0012-repair-plan.md) | `afaf79d` | review |
| [2026-09-22-review-exp-006-preregistration](2026-09-22-review-exp-006-preregistration.md) | `f3118c1` | review |
| [2026-09-22-review-r-a-claims-wording](2026-09-22-review-r-a-claims-wording.md) | `747c2e2` | review |
| [2026-09-22-review-r-b-measurement-controls](2026-09-22-review-r-b-measurement-controls.md) | `422610a` | review |
| [2026-09-22-review-research-from-start](2026-09-22-review-research-from-start.md) | `4a30997` | review (full) |
| [2026-09-23-exp-006-run](2026-09-23-exp-006-run.md) | `3338291` | run |
| [2026-09-23-r-c-input-cache-identity](2026-09-23-r-c-input-cache-identity.md) | `1d48e0b` | build |
| [2026-09-23-r-d-regression-verification](2026-09-23-r-d-regression-verification.md) | `117b259` | build |
| [2026-09-23-review-r-c-input-cache-identity](2026-09-23-review-r-c-input-cache-identity.md) | `934c04d` | review |
| [2026-09-23-review-r-d-regression-verification](2026-09-23-review-r-d-regression-verification.md) | `9faedef` | review |
| [2026-09-26-adr-0013-stage1-model-set](2026-09-26-adr-0013-stage1-model-set.md) | `36e7c00` | plan |
| [2026-09-26-adr-0014-adoption](2026-09-26-adr-0014-adoption.md) | `29c29e1` | owner decision |
| [2026-09-26-exp-003-preregistration](2026-09-26-exp-003-preregistration.md) | `74d588c` | plan |
| [2026-09-26-exp-003-run-part1](2026-09-26-exp-003-run-part1.md) | `85d2495` | run |
| [2026-09-26-exp-003-run](2026-09-26-exp-003-run.md) | `f910b15` | run |
| [2026-09-26-re1-format-response-proposal](2026-09-26-re1-format-response-proposal.md) | `c164560` | plan |
| [2026-09-26-review-adr-0013-stage1-model-set](2026-09-26-review-adr-0013-stage1-model-set.md) | `950240a` | review |
| [2026-09-26-review-adr-0014-adoption](2026-09-26-review-adr-0014-adoption.md) | `7fe6fdc` | review |
| [2026-09-26-review-exp-003-preregistration](2026-09-26-review-exp-003-preregistration.md) | `b0af71b` | review |
| [2026-09-26-review-exp-003-run](2026-09-26-review-exp-003-run.md) | `31f9b10` | review |
| [2026-09-26-review-exp-006-run](2026-09-26-review-exp-006-run.md) | `02bfca7` | review |
| [2026-09-26-review-full-review-reframe-to-re](2026-09-26-review-full-review-reframe-to-re.md) | `d386bd2` | review |
| [2026-09-26-review-re1-part1](2026-09-26-review-re1-part1.md) | `ff370c6` | review |
| [2026-09-26-review-research-reframe-to-re](2026-09-26-review-research-reframe-to-re.md) | `7327a0c` | review (full) |
| [2026-09-26-review-research-stage1-gate](2026-09-26-review-research-stage1-gate.md) | `9710acb` | review (full) |
| [2026-09-26-review-stage1-decision](2026-09-26-review-stage1-decision.md) | `4551708` | review |
| [2026-09-26-review-stage1-gate-full-review](2026-09-26-review-stage1-gate-full-review.md) | `0db6bd7` | review |
| [2026-09-26-stage1-decision](2026-09-26-stage1-decision.md) | `beeecf3` | run |
| [2026-09-27-adr-0016-acceptance](2026-09-27-adr-0016-acceptance.md) | `cf504b8` | owner decision |
| [2026-09-27-r-e2-tformat-builders](2026-09-27-r-e2-tformat-builders.md) | `2453f9a` | build |
| [2026-09-27-r-e2-tformat-c-sizing](2026-09-27-r-e2-tformat-c-sizing.md) | `6068c81` | build |
| [2026-09-27-r-e2-tformat-c-sources](2026-09-27-r-e2-tformat-c-sources.md) | `3770af5` | build |
| [2026-09-27-r-e2-tformat-d-rewrite](2026-09-27-r-e2-tformat-d-rewrite.md) | `2183c95` | build |
| [2026-09-27-re1b-statistical-specification](2026-09-27-re1b-statistical-specification.md) | `50d3556` | plan |
| [2026-09-27-review-adr-0016-acceptance](2026-09-27-review-adr-0016-acceptance.md) | `7e4807a` | review |
| [2026-09-27-review-r-e2-tformat-builders](2026-09-27-review-r-e2-tformat-builders.md) | `901a099` | review |
| [2026-09-27-review-r-e2-tformat-c-sizing](2026-09-27-review-r-e2-tformat-c-sizing.md) | `caefe48` | review |
| [2026-09-27-review-r-e2-tformat-c-sources](2026-09-27-review-r-e2-tformat-c-sources.md) | `ff26331` | review |
| [2026-09-27-review-r-e2-tformat-d-rewrite](2026-09-27-review-r-e2-tformat-d-rewrite.md) | `38dddf6` | review |
| [2026-09-27-review-re1b](2026-09-27-review-re1b.md) | `3d53a78` | review |
| [2026-09-28-owner-defers-count-review](2026-09-28-owner-defers-count-review.md) | `32f67e6` | owner decision |
| [2026-09-28-r-e2-archive-refit](2026-09-28-r-e2-archive-refit.md) | `3c02a7f` | build |
| [2026-09-28-r-e2-extraction-inputs](2026-09-28-r-e2-extraction-inputs.md) | `99cc9fc` | build |
| [2026-09-28-r-e2-paired-estimators](2026-09-28-r-e2-paired-estimators.md) | `1be87c3` | build |
| [2026-09-28-r-e2-tformat-c-rewrite](2026-09-28-r-e2-tformat-c-rewrite.md) | `954e70a` | build |
| [2026-09-28-r-e2-tformat-manifests](2026-09-28-r-e2-tformat-manifests.md) | `0a00108` | build |
| [2026-09-28-r-e3-validation-preregistration](2026-09-28-r-e3-validation-preregistration.md) | `254dc66` | plan |
| [2026-09-28-r-e4-format-validation](2026-09-28-r-e4-format-validation.md) | `df58ff6` | run |
| [2026-09-28-review-r-e2-archive-refit](2026-09-28-review-r-e2-archive-refit.md) | `1d38afb` | review |
| [2026-09-28-review-r-e2-extraction-inputs](2026-09-28-review-r-e2-extraction-inputs.md) | `06d14ad` | review |
| [2026-09-28-review-r-e2-paired-estimators](2026-09-28-review-r-e2-paired-estimators.md) | `b6b87f6` | review |
| [2026-09-28-review-r-e2-tformat-c-rewrite](2026-09-28-review-r-e2-tformat-c-rewrite.md) | `51b0dbd` | review |
| [2026-09-28-review-r-e2-tformat-manifests](2026-09-28-review-r-e2-tformat-manifests.md) | `aa40d39` | review |
| [2026-09-28-review-r-e3-validation](2026-09-28-review-r-e3-validation.md) | `58c4d2a` | review |
| [2026-09-28-review-r-e4-validation](2026-09-28-review-r-e4-validation.md) | `19b7dd7` | review |
| [2026-09-29-dgx-spark-plan](2026-09-29-dgx-spark-plan.md) | `25153f5` | plan |
| [2026-09-29-r-e5-closeout](2026-09-29-r-e5-closeout.md) | `fc389fa` | plan |
| [2026-09-29-r-f-sft-accounting](2026-09-29-r-f-sft-accounting.md) | `5007be2` | build |
| [2026-09-29-r-g-owner-choices](2026-09-29-r-g-owner-choices.md) | `21cafd8` | owner decision |
| [2026-09-29-r-g-symmetric-design](2026-09-29-r-g-symmetric-design.md) | `c4c4359` | plan |
| [2026-09-29-review-dgx-spark-plan](2026-09-29-review-dgx-spark-plan.md) | `15a9a1e` | review |
| [2026-09-29-review-r-e5-closeout](2026-09-29-review-r-e5-closeout.md) | `f7d86cf` | review |
| [2026-09-29-review-r-f-accounting](2026-09-29-review-r-f-accounting.md) | `09025a9` | review |
| [2026-09-29-review-r-g-design](2026-09-29-review-r-g-design.md) | `9238585` | review |
| [2026-09-29-review-r-g-owner-choices](2026-09-29-review-r-g-owner-choices.md) | `abf86f8` | review |
| [2026-09-29-review-research-re5-gate](2026-09-29-review-research-re5-gate.md) | `d57c99d` | review (full) |
| [2026-09-29-review-research-rg-gate](2026-09-29-review-research-rg-gate.md) | `e22eaf3` | review (full) |
| [2026-09-29-review-sft-source-build](2026-09-29-review-sft-source-build.md) | `3ba0695` | review |
| [2026-09-29-review-spark-environment-build](2026-09-29-review-spark-environment-build.md) | `c204035` | review |
| [2026-09-29-sft-source-build](2026-09-29-sft-source-build.md) | `98bb809` | build |
| [2026-09-29-skill-sonnet55-codex-alignment](2026-09-29-skill-sonnet55-codex-alignment.md) | `94a85bd` | build |
| [2026-09-29-spark-environment-build](2026-09-29-spark-environment-build.md) | `6320fb9` | build |
| [2026-09-30-review-sft-rewriter-pilot-read](2026-09-30-review-sft-rewriter-pilot-read.md) | `65aa12d` | review |
| [2026-09-30-review-sft-rewriter-pilot-requests](2026-09-30-review-sft-rewriter-pilot-requests.md) | `7878625` | review |
| [2026-09-30-sft-rewriter-pilot-read](2026-09-30-sft-rewriter-pilot-read.md) | `1484509` | build |
| [2026-09-30-sft-rewriter-settings](2026-09-30-sft-rewriter-settings.md) | `0d2b6a0` | build |

### Commits without a newly added log

These are not counted as additional sessions. Amendments within an existing session and owner edits cannot be separated reliably from git alone.

| Commit | Type | Subject |
|---|---|---|
| `68de9b8` | build | exp: send SFT rewriter pilot requests under the committed plan; fix pandas-3 missing-value checks |
| `149c3d8` | build | fix: create the remote results directory before the Spark client writes to it |
| `0bc0e3d` | owner decision | docs: record owner answer on overnight Spark use (keep plan order) |
| `55026d0` | build | feat: Spark access helper and compute config; fix backend fallback order before first serving attempt |
| `056a93a` | owner decision | docs: human decision |
| `a3e524e` | owner decision | docs: accept ADR-0021 (E1); recommend NVIDIA NVFP4 Gemma for ADR-0022 B |
| `791f679` | build | docs: record existing Spark-built vLLM image; revise ADR-0021 options |
| `6fb93a6` | build | docs: correct Spark Docker access statement in ADR-0021 |
| `5faf522` | owner decision | docs: record owner's rewriter-hardware answer and Spark proposal |
| `732c6c9` | owner decision | docs: human decision |
| `f8f1f16` | owner decision | docs: human decision |
| `f3e8f71` | owner decision | docs: human decision |
| `ba14233` | owner decision | docs: accept ADR-0015 (option 1); stage R-E as R-E1 to R-E5 |
| `d51bb6d` | build | docs: review skill routes the independent Stage-level review to Codex; Fable 5.1 is not available on the owner's plan |
| `01288f2` | owner decision | docs: owner answers (a) to ADR-0013 sub-decision (b); STATUS Next is the full review, then the Stage 1 decision |
| `2d9e7a2` | build | docs: compute.md records public DGX Spark fine-tuning numbers (second-hand) and a planning estimate |
| `b65b670` | owner decision | docs: Qwen3-4B/8B weights deleted by the owner; DGX Spark answer needed before R-G |
| `4b6db8c` | owner decision | docs: owner skips EXP-004 and EXP-005 (Stage 1 model set, option 3); STATUS Next is ADR-0013 |
| `0c365c6` | build | docs: STATUS records that Qwen3-14B is not cached and the measured Qwen2.5/Qwen3-14B download sizes |
| `dac3d40` | build | docs: review-step reply ends with a plain-language account of the reviewed step |
| `bc188f5` | build | docs: review-step skills ping the owner when a full research review is due (ADR-0009 addendum) |
| `5860810` | run | exp: EXP-006 done, branch 3 (Reframe, Llama-3.1-8B), Bonus gate shut |
| `f8e05c6` | run | exp: EXP-006 paused after step 1 and the base arm; network to the Hub failed, resume driver recorded |
| `ee358e5` | build | chore: review-step skill recommends a model and effort per session type |
| `f6bed74` | build | chore: add the review-step project skill for reviews in fresh sessions (ADR-0009 addendum) |
| `6f826bf` | owner decision | docs: accept ADR-0008 (owner, 2026-09-18); pointer from ADR-0007 |
| `8beb551` | build | feat: cross-set mode keeps per-item test scores and reports paired post − base |
| `0491f8c` | build | chore: judge model id and endpoint move from the config to .env |
| `8fed9e7` | owner decision | docs: rewriter runs as Claude Code sub-agents on Haiku 4.5, not the API |
| `cbfde16` | owner decision | docs: record owner's choice of T-heldout rewrite model and judge |
| `fa336c8` | plan | exp: pre-register EXP-009 T-2x2 artifact audit |
| `25be2f2` | build | fix: address findings of the two onboarding dry runs |

## Appendix B: step-review impact coding

| Review commit (log in Appendix A) | Class | Observable contribution |
|---|---|---|
| `ee42c03` | M | Added semantic-baseline safeguard to validation. |
| `ceb52df` | M | LMSYS sending/licence gap changed the source options. |
| `b61c6ed` | M | Computed v1 sensitivity of amended rule before owner acceptance. |
| `cbc88b1` | I | Qualified validation margin and existing branch; no new branch. |
| `00b9995` | M | Rejected ineffective per-source-matching option; required slice-rule ADR. |
| `d1c57e4` | I | Direction/scaffold/version limitations and stale status. |
| `9f8201e` | M | Required saved item scores for paired uncertainty. |
| `c85f443` | I | Dolci selection and two-label overlap scope; limit renumbering. |
| `839e3a4` | M | Proposed the adopted Dolci exclusion before v2 build. |
| `3150923` | M | Sign/exposure checks and split replication from residual protocol. |
| `ab2941c` | I | Genre-specific sign and unavailable replication scope. |
| `08ceb60` | M | Corrected runtime estimate; PID/log and sleep protection missing. |
| `e665e3a` | M | Missing Heidari loader/protocol changed the next prerequisite. |
| `91c4bf0` | M | Undeclared BH rule became an explicit owner/ADR choice. |
| `3652e5b` | M | Owner BH option needed executable adoption, not ignoring a field. |
| `c225d73` | I | BH is not a global guarantee; executable fix already made. |
| `804ad5e` | M | Corrected float32 download budget and Bonus floor proposal. |
| `ba20466` | I | Reproduced branch and qualified per-source implications. |
| `afaf79d` | V/E | Repair plan verified; owner-answer typo and model-routing maintenance. |
| `f3118c1` | I | Curated-arm traffic exposure and Bonus-floor reading; rule retained. |
| `747c2e2` | I | Removed residual construct/novelty overclaims. |
| `422610a` | V/E | Repair tests and old decision equality reproduce; no material correction. |
| `934c04d` | V/E | Cache identity failures reproduce; STATUS-only update. |
| `9faedef` | V/E | Regression reproduced; minor field-list/history notes. |
| `950240a` | M | Rejected ineffective rule-C option and post-result all-sets reinterpretation. |
| `7fe6fdc` | I | Endpoint candidate role and stale calibration text; later full review corrected its own wording. |
| `b0af71b` | I | Source/sign reading before run; citation status cleanup. |
| `31f9b10` | I | Signed ranking is not evidence of signal removal. |
| `02bfca7` | I | IFEval localisation; later full review corrected stronger causal reading. |
| `d386bd2` | V/E | Review of a full review; confirmed existing corrections. |
| `ff370c6` | M | Corrected option cost/source aggregation and new-source requirement. |
| `4551708` | I | LPO surface condition reported; later full review corrected absence claim. |
| `0db6bd7` | V/E | Review of a full review; procedural rule codified, no new experiment finding. |
| `7e4807a` | M | Counterexample to length flag required later interpretation repair. |
| `901a099` | I | Directional null and conditional-yield qualifications; no gate change. |
| `caefe48` | M | Top-up guards and sensitivity changed prospective continuation instructions. |
| `ff26331` | M | Freshness consumed its own inputs; sizing ignored joint uncertainty. |
| `38dddf6` | M | Conditional yields cannot size fresh C; completed blocked-request rule. |
| `3d53a78` | M | Length guard counterexample; missing W branch mappings and bound wording. |
| `1d38afb` | V/E | Archive refit reproduces; outdated tolerance pointer corrected. |
| `06d14ad` | V/E | Extraction identity/count census verifies; no new corrective finding. |
| `b6b87f6` | I | W and W_lb have different source support. |
| `51b0dbd` | V/E | Rewrite ledger and counts reproduce; no changed rule/branch. |
| `aa40d39` | I | Reproduced manifests/gates; retained source-support/input qualifications. |
| `58c4d2a` | V/E | Pre-registration pre-flight reproduces; disclosed limits retained. |
| `19b7dd7` | V/E | Decision intervals/branch reproduce; no discrepancy. |
| `15a9a1e` | M | Recorded actual owner decision; corrected licence basis/fallback handoff. |
| `f7d86cf` | V/E | Close-out reproduces; two documentation consistency cleanups. |
| `09025a9` | M | Measured step/truncation implications of the budget alternatives. |
| `9238585` | M | Scaffold-only gate passes; corrected request budget and licence option. |
| `abf86f8` | M | Pin/secret conflict and absent validation stop rule before rewriting. |
| `3ba0695` | M | Prefix-capped pool head biased pilot sampling; changed sampling frame. |
| `c204035` | M | Crash count corrected; nonidentical repeat requests required a controlled check. |
| `65aa12d` | M | Corrected language repair option and computed re-pilot operating characteristics. |
| `7878625` | M | Reproduced repeat differences, realised-n power and shared-original blinding limit. |
