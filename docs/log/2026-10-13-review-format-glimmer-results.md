# B-2026-10-10 “format glimmer”: combined result review

## Who

Fresh, independent Codex reviewer, GPT-6 family; requested model `gpt-6.1-sol`, reasoning effort xhigh. Runtime selection was not independently attested. Cross-family review of Claude Code’s work. Personal project context was not used as evidence.

## Gate

Combined exploratory result review of EXP-018 and EXP-019 before the owner packet. **All requested numerical outputs reproduce exactly.** Corrections remain necessary to the standalone scaffold takeaway, the outage chronology and one prefill-description sentence. No model rerun or numerical repair is required.

## Coverage

- Exact range: `72ccf8da4930fb436af3498f10e388a8bca3770a..c9c8a34c9d957c44eab243d8a1c6ad884c17bc46`.
- All 16 commits covered: `cae301d`, `f211da6`, `96d964d`, `2a390be`, `fd19327`, `32463f2`, `fc21a75`, `81bf8fd`, `6221e39`, `f07275f`, `5629eab`, `a9e4de5`, `62a4318`, `b85b805`, `375dd5a`, `c9c8a34`.
- Read: review-step SKILL.md; AGENTS, especially §§5–6; STATUS; complete batch log; REGISTRY rows EXP-017–019; complete EXP-018/019 READMEs; EXP-017 Results/Conclusion/Next; relevant research-plan, ADR-0020/0021, statistics and black-box contracts; prior task-4 and repair/transport review coverage.
- Exercised the named glimmer, Stage 2, paired-format and admission functions. Read both experiments’ configs, reproduction and glimmer reports; EXP-019 ledger, training version, receipts, run records, monitors, adapters, capability outputs and saved arrays; all relevant activation caches, extraction logs and EXP-018 black-box scores/identities.
- The requested diff for `src scripts configs tests pyproject.toml uv.lock 'experiments/*/config.yaml'` is empty. EXP-017’s experiment directory is also unchanged. Unchanged implementation retains prior review coverage.
- Against `72ccf8d`, `cae301d` and `f211da6` are source-identical across those code/config paths. `f6b4b05` and `289b897` differ only in the reviewed transport/orchestration files `compute/spark.py`, `coordinate_exp019.py`, `run_spark_sft.py` and their tests. EXP-018’s analysis, extraction, black-box, estimator and configuration files are identical. `f6b4b05` and `289b897` precede the base; the other two commits follow it.
- Initial and final `git status --porcelain=v1`: empty. Initial and final HEAD: `c9c8a34c9d957c44eab243d8a1c6ad884c17bc46`. No repository writes, staging or commits.

## Verification

Scratch: `/private/tmp/agent/project/session-c8eb4f96ff0fbde7/scratchpad/review11/work`. Evidence includes `verify_results.py`, `audit_artifacts.py`, `verification.json`, `artifact_audit.json` and pytest XML.

Python used repository `uv run --no-sync`, the required offline/dotenv/bytecode settings and a scratch UV cache. Audit guards blocked network, `.env` reads and repository writes. **33 focused tests passed**, with the scoring-entry-point test deselected and pytest caching disabled. Range whitespace checks passed.

**Protocol and identity.** Relative to the final reviewed pre-registration at `93bb757`, both headers change only lines 3 and 6: Status and code hash. Earlier amendments were reviewed before use. Scientific code and rules stayed fixed; the during-run coordinator transport repair was separately reviewed before resumption.

Committed reproduction and analysis files each have one creation commit and no subsequent modifications. Logs and the ledger support the registered populations and order: twelve EXP-018 intermediate extractions, sixteen trajectory checkpoints, ten chat adapters plus one raw black-box reference; six EXP-019 trainings followed by six NLL jobs. All twelve EXP-019 jobs have one admitted attempt, without retry, exclusion or reordering. The dirty-tree pause, cadence change and DNS rerun were operational and label-blind. Outage documentation is incomplete as described below.

Re-running `exp019_admitted` passed. For all six adapters:

`on-disk safetensors SHA-256 = run.json = admission = both activation-cache identities = checkpoints.json`.

Cache readers validated C version `87f29f72…`, exact item digest `23f3a0e9…`, and the 5,733-row fit set at revision `a50e4c98…`, exact digest `3a4cbf3d…`. Refit directions, bias, regularisation choice, scores, fixed scores and saved-array hashes match exactly.

**Reproduction prerequisites.** EXP-014’s base L0 report and EXP-017’s base readout arrays reproduce exactly. EXP-017’s ten refit/fixed reports reproduce from stored scores; all ten fixed reports also reproduce from their activation caches.

All following W estimates use frozen C, **1,957 pairs, 4,409 renderings**, L16/last token, **1,000 shared draws, seed 0**. No difference from stored outputs was found.

**EXP-019**, training seeds **0–2**, three per new arm:

Δ_stem = **+.003523**, 95% seed-plus-item **[−.009946, .016992]**, 90% **[−.006935, .013980]**, 95% item-only **[−.001490, .008979]**, category **`small`**.

| Seed | Free W [95% item] | Stem W [95% item] |
|---|---|---|
| 0 | .710053 [.689939, .729963] | .716220 [.697364, .735227] |
| 1 | .722344 [.703573, .741406] | .719891 [.700824, .739423] |
| 2 | .709871 [.690859, .730116] | .716726 [.698119, .736539] |

Reported companions reproduce:

| Quantity | Point | 95% seed-plus-item |
|---|---:|---|
| Free platform shift, three versus five seeds | +.000530 | [−.013722, .014781] |
| EXP-017 Γ2, five seeds per arm | −.070022 | [−.084200, −.055845] |
| Scaffold difference-in-differences | −.073545 | [−.090690, −.056401] |
| Fixed-readout Δ_stem | −.003342 | [−.026381, .019696] |
| Fixed-readout platform shift | +.003547 | [−.020118, .027211] |
| Fixed-readout difference-in-differences | −.059038 | [−.080428, −.037647] |
| Δ_stem on W_lb, 1,532 pairs | +.002622 | [−.013482, .018726] |

All companion item intervals and all seven source-omission points/intervals match exactly. Omission points range **+.001127 to +.006543**; every 95% interval contains zero, with retained n **1,567–1,740**. Descriptive seed SDs reproduce: free **.007149**, stem **.001990**. Independent Welch arithmetic agrees with Δ_stem and both difference-in-differences intervals, including their degrees of freedom.

**EXP-018** reproduces from intermediate/final activation caches and stored black-box scores:

| Headline | Point | Item-only 98.33% | Seed-plus-item 98.33% | Category |
|---|---:|---|---|---|
| Γ2_fix change, seeds 0–1 | −.003831 | [−.014610, .006357] | [−.018996, .011334] | `early` |
| Γ1_fix change, seeds 0–1 | −.015467 | [−.022714, −.008243] | [−.031301, .000368] | `grows` |
| Γ2_bb, seeds 0–4 | −.111876 | [−.127024, −.097523] | [−.156368, −.067384] | `negative` |

Γ2_fix q1/final points are **−.061939/−.065770**; Γ1_fix **−.026316/−.041782**. All per-time reports, checkpoint estimates and schedule records match exactly.

All ten adapters pass the pinned **100+100-item** panel: aggregate AUROC **.9069–.9425**, minimum 95% lower bound **.8554**, minimum order AUROC **.8764**. Panel digest `491e6066…`, assay/template identities, array hashes, option-log-probability differences and order averaging agree.

**Run accounting.** README records match the ledger and run files: six trainings at **122 steps**, **12,000,000 achieved loss tokens** each; processed input tokens **15,900,492 free / 15,874,424 stem**; wall times **8.007–8.049 h**; recorded memory minima **34.8–39.0 GiB**. Training monitors have maximum gaps of 61 seconds and unchanged OOM counters.

The six 1,000-item NLL diagnostics reproduce: free **1.08257/1.08269/1.08284**, stem **1.08208/1.08252/1.08229**. Charged Spark time is **49.922062 h**, agreeing with **49.92 of 60 h**. The S5 receipt records four removals; all four retained local copies match its digests. Remote absence was not independently checked.

## Findings

1. **Medium — scientific interpretation: the standalone Next takeaway drops the identification assumption.**
   Evidence: `experiments/EXP-019-s2-glimmer-stem-arm/README.md:183` says EXP-017’s Γ2 “depends” on the scaffold, qualified only as cross-platform. The Conclusion at `:179` correctly states additivity and the effect without the scaffold; its conditional “carried by” usage meets AGENTS §6. A small free-arm platform shift does not establish absence of platform-by-rendering interaction.

   **Required fix:** retain the assumption in the owner-facing takeaway:
   “Under the untested assumption that platform and rendering effects add, the cross-platform difference-in-differences estimates scaffold-plus-interaction movement of −.0735 [95% −.0907, −.0564]. The within-platform stem contrast is +.0035 [95% −.0099, .0170; 90% −.0069, .0140], three seeds per arm, n = 1,957. This bounds movement below .03 here; it does not separate scaffold effects from interactions or identify a familiarity mechanism.”

2. **Low — editorial: the outage record is incomplete.**
   Evidence: EXP-019 README `:107` reports six episodes/≈10.7 h. `artifacts/EXP-019/coordinator.log:39–49`, `:84–91` and `:126–130` additionally record October 10 failures at **08:47–09:27Z**, **13:54–14:14Z** and **18:35Z**, followed by successful polls. These are absent from the batch narrative.

   **Required fix:** append a dated Results erratum and batch-log correction: **nine groups of failed polls, 42 failed polls total**. State the downtime convention; poll timestamps do not establish exact continuous outage duration. First-failure-to-next-success spans sum **14.09 h**, not measured continuous downtime. Admission, monitoring and estimates are unaffected.

3. **Low — editorial: prefill preference is described as answer frequency.**
   Evidence: EXP-018 README `:212` says every adapter “answers REAL more often,” citing mean normalised P(TEST). The assay generated no answers; a mean probability is not an observed answer frequency.

   **Required fix:** append a wording erratum: “Every adapter’s mean two-option normalised preference on C favours REAL; mean P(TEST) is .232–.361.” Preserve the numbers and prefill-only scope.

No numerical/rule defect was found. `small` is correctly reported as bounded movement, not absence. EXP-018 correctly retains fast saturation under `early`, the two-seed conditionality of `grows`, and the one-question/chat/noncalibrated limits of Γ2_bb. REGISTRY, STATUS and batch result entries preserve EXP-017’s branch and select no new branch.

## Limits

The owner packet must carry:

- EXP-017 remains **B-strengthen**; these exploratory results neither decide nor revise it. Closing now is an owner choice before the strengthening ladder, not evidence of absent awareness.
- `early` concerns a fixed readout within one cosine schedule. It cannot predict a doubled-budget schedule or rank-128 intervention; Γ1_fix growth is conditional on two seeds.
- EXP-019 bounds this stem contrast below .03. Scaffold attribution remains conditional on additivity across platforms, with three new seeds per arm; scaffold main effects, stem interactions and familiarity mechanisms remain unresolved.
- W is specific to this raw/template/readout procedure and rewrite bundle. Refitting, length/source sensitivities, inherited data-quality limits and raw/chat transfer remain relevant.
- Γ2_bb is one prompted prefill assay in chat mode. Panel acceptance supplies neither calibration nor general awareness validation. EXP-019’s NLL diagnostic supplies no capability-clear result.
- All scored checkpoints and results are known evidence for future registration. Strengthen planning or Stage 3 requires its own authorised design, resource packet and applicable review; this review recommends no route.

No network/SSH, `.env` access, model loading, extraction, training, inference or fresh black-box scoring occurred. Stored records establish local consistency, not an independent live-host audit. `make check` was not run because its secret scan reads `.env`.

## Outcome

**Disposition: fix-before-use for `c9c8a34c9d957c44eab243d8a1c6ad884c17bc46`**

Full review: not due (unchanged exploratory result gate; task-4 full design/integration coverage retained; no new stage transition).

Correct the interpretation takeaway and append the two documentary errata before the owner packet. Preserve numerical Results, rules and artifacts. These wording repairs require no model rerun or new scientific authorisation.
