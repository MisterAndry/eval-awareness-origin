# ADR-0023: Bounded work batches and a minimal symmetric Stage 2

**Date:** 2026-09-30
**Status:** proposed (owner items W, P and S in `docs/TODO-for-human.md`)

## Context

The owner requested an independent full research review focused on speed. The [review and census](../log/2026-09-30-review-research-workflow-speed.md) cover the last full review and `e22eaf3..65aa12d`, with workflow history from 2026-09-17. They reproduce the complete rewrite-pilot report and distinguish productive work, scientific safeguards and avoidable handoffs.

The bottleneck has two parts: every session needs a human relay, and the next SFT measurement inherits optional work. Neither is necessary for preserving a prospective scientific test. Conversely, dropping symmetric rewriting, the data-quality gate, independent rule review or training-seed replication would change the experiment's meaning.

**This document is a proposal, not executable instructions.** No live rule, skill, research-plan clause, config, threshold, manifest or Result is changed by this review. W, P and S are independent owner choices. Silence accepts none of them. The existing failed-pilot stop remains in force.

## Options considered

| Choice | Recommended option | Alternative and effect |
|---|---|---|
| W: workflow | W1: one authorised batch, automatic internal handoffs, review at scientific gates | W0: current separate-session/step-review process; preserves the human relay and its waiting time |
| P: failed pilot | P1: bounded development on spent pilot data, then one fresh final check | P0: current TODO option 1 or 2 with separate plan/re-pilot sessions; no bounded development permission; option 3 remains an unrecommended post-hoc threshold change |
| S: first measured pilot | S1: base plus five seeds each of the two symmetric WildChat arms | S0: retain ADR-0020 Q4's 21 runs, Dolci calibration, chat companion and prebuilt Strengthen reserve |

## Proposed decision W1: owner workflow

### One batch, three human contacts through a Stage 2 result

1. **Owner chooses W/P/S and starts the batch once.** The batch records objective, allowed tasks, scientific boundaries, artifacts, model roles, resource limits, data permitted on each machine, allowed retries and the exact conditions for stopping. An answer can authorise development and automatic independent review together; it does not authorise an unknown final training budget.
2. **Agents develop, self-check and hand off without copied reports.** The coordinator reads STATUS and the accepted batch record. Workers implement and test. Fresh reviewers read the exact git range and saved artifacts. They return a disposition for that range. A blind label reader starts without the key or per-item judge verdicts. A resume is useful for a worker but is not a cold independent review.
3. **Owner receives one training-release packet.** It includes accepted data digests, both quality/manipulation gates, trainer parity/smoke evidence, the reviewed pre-registration, explicit seeds, measured cost, unresolved limits and a ready launch command. One answer releases that concrete run family or changes its scope. Scientific choices that arise during development are bundled here if independent work can proceed meanwhile.
4. **Agents run, collect and independently verify the result.** They execute every registered seed without optional stopping, reproduce the decision and report it. Engineering continuations use the same batch log. A new scientific branch such as Strengthen is prepared but waits for the owner's third contact: a decision on the next batch.

Thus routine engineering substeps have **zero additional human contacts**; an independent review also has zero when already included in the batch. Batch start, measured training release and next scientific branch each cost one. With only manual interactive clients, the fallback is one owner launch per batch and one launch per required external review, still no copying of reports. Zero-touch handoff is conditional on CLI permissions/authentication working; no unattended execution was tested by this review.

### Review policy

| Step | Required verification | Separate fresh review |
|---|---|---|
| Scientific design, new decisive rule, changed selection/acceptance population | Known evidence, score blindness, operational rule and pre-flight, executable implementation | Required before relevant unseen outputs/scores; combine linked choices in one review |
| Run or final data validation with a decisive number | Complete reproduction, uncertainty, branch and claim scope | Required before consuming the result downstream |
| Numerical engine: estimator, mask, matching, cache identity, budget, trainer integration | Tests that expose a wrong result; parity/reproduction on authorised data | Required once on the integrated path before its first consequential use; not after every file/session |
| Mechanical build, download, monitor, restart, pin already chosen inputs | Automated checks, hashes, smoke where relevant | Batch review at integration; no dedicated review per continuation |
| Recording an exact owner choice; pointers, wording with no scientific claim change | Diff and consistency checks | None; include in the next gate's range |
| Correcting a substantive scientific claim | Evidence and exact wording | Review with the affected scientific gate; a mere typo needs none |
| A completed independent review | Record disposition and follow-ups | No automatic review of the review; reopen for concrete contradictory evidence |

The reviewer records `pass`, `fix-before-use`, or `owner-decision`, with severity and evidence. A reproduction that finds no defect is valuable insurance; it is not evidence that another identical review is needed. Corrections are fixed within the batch. Recheck the corrected risk and changed dependencies, not every prior result again.

**Full research review:** at the completed Stage 2 and Stage 3 transitions before the next confirmatory stage, at a changed construct/endpoint/identification design, at a cross-experiment contradiction, or on owner request. The first Stage 2 pre-registration gets one combined full readiness/design review of the complete batch, replacing its separate step review. Several ADRs within that same unchanged scientific gate do not each trigger another full review. Remove the 12-review trigger. Once per week of active work, the coordinator reports progress, blocked time and whether a new scientific trigger exists; that is a status check, not another mandatory full review. A second material defect escaping a gate triggers a targeted independent audit of that path, not a verdict-word count.

### Autonomy and stops

- Engineering planning, implementation, tests and repair may occur in one session. Sessions may continue within the authorised batch until a deliverable/gate or a genuine context/resource limit. One task means one coherent batch objective, not one tool action or one commit.
- A scientific run starts only from a committed, reviewed pre-registration and executable version. It changes no scientific code or rule. A failure checkpoints the run; a repair returns to build mode, is committed and reviewed for its impact, and gets the required amended pre-registration/version before resumption. Code and scores never co-evolve inside a nominally frozen run.
- A data-development failure may use the batch's pre-authorised repair envelope. No fresh confirmation set is repeatedly consumed until success. Failed finals, altered thresholds, recipe/endpoint/source/response-policy changes, a new dataset population outside the envelope, new external data permissions, or costs outside the approved envelope stop dependent work for the owner.
- A correct result does not authorise the next experiment automatically. The owner may authorise an explicit conditional next action in advance; the coordinator checks its predicate mechanically and records the evidence. Strengthen remains a new experiment and any recipe change retains its ADR requirement.
- Research/verification delegation and fresh reviewer launches are authorised only if named in the batch. Dataset rewriting still follows the specific approved model and route; coding/review model choice never changes it. No concurrent writers in one checkout; independent read-only review or isolated worktrees are allowed only for named tasks.

### Reduce ceremony while preserving evidence

- Keep STATUS's **45-line ceiling** and the existing check, but use short bullets and links. Do not fill 45 lines with paragraph-sized bullets. Update it at a real handoff/gate or interruption, not for a progress ping or a duplicate 'reviewed' label.
- One append-only **batch log**, with dated session/commit entries and identities, replaces a new log file for every engineering continuation. Independent reviews and decisive runs retain distinct records. This is a proposed replacement of the current per-session-file duty, not permission to omit a handoff record now.
- TODO holds choices/actions requiring the owner: scientific scope, changes to fixed decisions, spending/access outside the envelope, and private backups the agent cannot perform. No TODO for routine ordering, an already authorised continuation, or a renderer setting fully determined by the approved plan. Ask once for related choices.
- One ADR per consequential scientific/resource/workflow decision. One ADR may contain several linked choices and later explicit amendments. No ADR for implementing an already accepted constraint. No automatic rule growth from every recurring prose edit: first fix the source of truth or add a mechanical check; introduce a procedural rule only if it prevents an identified consequential failure.
- Run `make check` for each changed deliverable before its commit/gate. Repeating it on an unchanged tree is unnecessary. A final review still inspects scope/secrets and substantive invariants; a passing test suite is not scientific validation.
- Model recommendations are role defaults, not a fresh catalogue search, vendor-performance claim or guaranteed error independence. Do not create model-policy work on the critical path.

## Proposed decision P1: repair the rewrite path once, with a bounded final check

The numerical home of the failed pilot is [datasets §5.2.1](../methods/datasets.md#521-sft-rewrite-path-and-build-pilot-plan-rewriter-settings-session-2026-09-30-fixed-before-any-request). The review's F1/F2 show why neither threshold relaxation nor a language-only repair is sufficient.

1. Declare all 100 v1 pilot originals, their outputs and labels **spent development data**. Preserve every old artifact/digest. Exclude these originals from the final quality-validation sample. Read their errors freely during development; no OLMo test scores may guide it.
2. Authorise at most **three candidate prompt revisions on those same originals**, one frozen serving/model stack, at most 600 new rewrite requests plus their filter/judge calls, and at most two working days of development. This is a cap, not a requirement to exhaust three candidates. Prompts preserve entities, subject attributes, instructions, answer multiplicity and language-dependent content. Resolve the English-only conflict explicitly before requests. Prefer a deterministic, versioned original-response language eligibility rule applied to both arms; its exact implementation, exclusions and limits (script is not language) must be pre-flighted and reviewed. Such a new filter changes the training population and requires a new pool/selection identity, including the same rule for future UltraChat cells.
3. Measure both **content/response correctness and the existing D8 full-rendering statistic** during development. Do not optimise solely for the TF-IDF gate; retain scaffold-only, stem and free/free controls and the content rubric. Prompt engineering that sees the text gate is declared instrument/intervention development. It cannot establish that OLMo uses the intended feature. If prompt repair alone leaves systematic misses, P1 permits one SFT-only judge-prompt version within the same three-candidate envelope; validate against the spent labelled cases and report this as development, not an independent sensitivity estimate. Keep the historical judge version unchanged for historical datasets.
4. Freeze one candidate and its code, pool/filter versions, hashes, selection order, final sample/stop plan, validation-reader instructions and cost. Independent review precedes new final outputs. Proposed final sample: the first **100 accepted pairs** from the next **at most 300 untouched originals** in the fixed pilot order (positions 101–400), stopping only on accepted count, never labels or gate values. If fewer than 100 pass, the final fails readiness. The 100-pair precision calculation keeps the historical one-sided 95% CP upper bound ≤ .15. The minimum-40 historical rule is not edited; this is a larger new-version final-check plan. Preserve the swap lower-bound ≥ .80 and sizing requirement. Specify a separate original-disjoint swap panel and fixed maximum request count in that plan; no A/R item's original appears in S. Freeze label files before opening the key or per-item verdicts.
5. Run **one** fresh final check, with a fresh blind reader and independent report verification. No second fresh retry is authorised by P1. A failure returns a prepared owner packet (failure class, cost, options), not a new unbounded plan/build/review loop. Passing allows the already authorised bulk-build phase; it does not release training. D8 is still applied to the exact pairs selected for training before a primary arm runs.

P1 extends the existing TODO option 1 with bounded development and permits option 2's SFT-only judge repair under one prospective envelope. It supersedes the old instruction to send v2 directly to a new pilot after only a plan session **only if selected**. It never changes v1's failed decision. Option 3 (raising the error threshold after seeing failure) is not recommended: it saves validation work by changing the tolerated intervention corruption, not by accelerating equivalent science.

## Proposed decision S1: first measurement with ten runs

Retain base and **`wild_free` + `wild_bench`, five training seeds each**, the frozen 6 M loss tokens per pass, two epochs, recipe, shared original responses, symmetric rewriting, common accepted originals, pairwise eligibility and exact loss-token fill. Keep Γ1 and Γ2, **m = 2**, their signs and their existing moves/bounded/inconclusive rules. Explicit seed values and sensitivity at five seeds are frozen in the later pre-registration. Five is a minimum design, not an adequate-power claim; an inconclusive outcome remains possible.

Defer the Dolci LoRA arm and its Fieller ratio, the exploratory chat extraction, and generating the doubled Strengthen reserve. Use the already allowed official-SFT side-by-side calibration. Keep the Strengthen cost plan and reserve identifiers, but generate extra data only after that branch is selected. This is a deliberate change of Q4 for time to first result, **not** a claim that the owner's existing no-cap choice automatically activates D13's cost drop order. It needs S1 acceptance.

Stage 3 remains the four symmetric source × format cells. S1 produces its two WildChat cells if the future recipe/budget/construction and preregistered reuse conditions permit. It cannot estimate source or interaction yet. A source effect still includes task mix and original responder; the eventual 2×2 must not be described as isolating curation or general awareness. Do not use an unrewritten free arm to save requests, train just one seed as a confirmatory result, replace W, or tune the frozen test set. A single first adapter is progress, not a Stage 2 verdict.

**Readiness retained:** audited A1 masks, tiny-model trainer parity, exact budgets, selected-pair D8 check, one full-budget `wild_bench` smoke at a non-primary seed (unscored on tests), a measured runtime quote, primary seed-plus-item inference, capability protocol/implementation, all exclusions and artifact identities, pre-registration, independent review and result reproduction. The unresolved MMLU 3–5-point route, perplexity comparator/rise policy and capability uncertainty must be resolved prospectively before training release. No new capability threshold is adopted here.

**Work removed from the first-measurement path:** Fieller if no ratio is reported; repaired d_null/β intervals if no new inferential claim uses them; Stage 3 factorial implementation, optional Needham/SAD/black-box work and robustness arms. Existing descriptive limitations remain. The joint item/training-seed uncertainty of Γ1/Γ2 is mandatory and cannot be deferred with the ancillary bootstrap.

**Proposed sequencing amendments:** ADR-0020's order still determines dependencies; local trainer/capability/statistics development can proceed while the rewrite path develops, within one batch. On the Spark, serving and training remain sequential. Under S1 the first bulk block fills the pilot budget plus a fixed exact-fill tail, not the doubled reserve; then servers stop, the free-machine check runs, and the full-budget smoke precedes measured SFT. This amends ADR-0021 S2's reserve-before-smoke requirement and its 21-run references, while retaining S1/S3–S10's safety, parity, data and provenance duties. There is no permission to train an unvalidated primary arm.

## Means of execution: verified capabilities, not an installed orchestrator

Checked locally on 2026-09-30: **Codex CLI 0.159.2**, `codex exec --help`; **Claude Code 2.1.285**, `claude --help`. These commands made no model call and changed no client settings. Official pages below were opened; status **verified as documented**, not end-to-end tested on this account.

| Client | Verified mechanism | How it serves this workflow |
|---|---|---|
| Codex | `exec`, stdin prompt, `--json`, `--output-schema`, `-o`, explicit `--sandbox workspace-write`; `exec resume <id>` | A coordinator can launch a worker/reviewer, save structured disposition and resume a worker by id. A new `exec` creates the cold reviewer; built-in `exec review` alone is a code review, not the research protocol. [Official non-interactive guide](https://learn.chatgpt.com/docs/non-interactive-mode) |
| Claude Code | `-p`, stdin, `--output-format json`, `--json-schema`, `--resume <id>`, tool permissions | Same sequential handoff, with a fresh `-p` invocation for review/labels. Keep project instructions loaded; `--bare` skips them and uses API authentication instead of the subscription login. [Programmatic guide](https://code.claude.com/docs/en/headless), [CLI reference](https://code.claude.com/docs/en/cli-reference) |
| Claude Code | Stop hooks can continue a session; `stop_hook_active` guards recursion | Optional self-check enforcement, not an independent reviewer or an unlimited retry loop. [Hooks reference](https://code.claude.com/docs/en/hooks#stop) |
| ChatGPT desktop / Codex tooling | Scheduled local-project/worktree tasks, when enabled; computer/app must be running | Optional watchdog/status reporting. Web tasks cannot directly use this Mac folder; CLI has no Scheduled management UI. Scheduling is not a scientific dependency engine. [Scheduled tasks](https://learn.chatgpt.com/docs/automations) |

**Implementation is a small bounded launch sequence, not a new agent platform.** Start with existing CLIs and one coordinator. Its handoff record in the batch log carries task id, author/reviewer role, input/output git hashes, artifact paths, checks, review coverage, next English prompt and `continue | review | owner | done`. The coordinator advances only after clean expected git state, required checks, reviewed hash and satisfied batch predicates. It must not execute an arbitrary command emitted in model prose. Launch one writer at a time; use explicit session ids, not `--last` in a multi-session workflow. Human-facing prompts remain Russian; stored repository records remain English.

One-time setup needs a harmless read-only handoff test on the owner's authenticated clients and a check of scoped permissions for git, scratch files and the already authorised Spark commands. That test was not run here. If unavailable, use the manual batch fallback. Do not bypass permission systems or switch to API billing to force unattended operation. Long Spark jobs need durable job ids/logs/checkpoints; do not rely on a CLI background shell surviving its parent process. Claude's documented print-mode shell cleanup makes this especially relevant. A coordinator may monitor/resume an authorised job; the job does not depend on a chat remaining open.

## Consequences and adoption checklist

Only after explicit answers, apply the selected parts in one adoption/build session:

- W1: replace AGENTS §5 and both local review-skill bodies with the drafts below; append the proposed ADR-0009 addendum; align §4's log row and §11's completion wording with batch records. Keep `.agents/` local/gitignored. Update consistency tests only where changed behaviour needs them; the 45-line check remains.
- P1: write the prospective development/final-check plan and new configs/versions; record spent/fresh boundaries and validation caps before requests. Update the existing failed-pilot TODO item's disposition with the owner's answer, preserving its history.
- S1: amend **future** clauses of ADR-0020 D1/D13 and ADR-0021 S2/S7/S8, research-plan §§2.2–2.4 and relevant method/readiness pointers together. Do not edit historical numbers or the recipe. The 21-run plan remains recorded as superseded history. Refresh estimates from the smoke before the owner releases training.
- Record the source of each owner authorisation once, rather than needing another recording-only session and review. W1 alone authorises no scientific scope reduction; S1 alone authorises no automatic session chain; neither bypasses the pilot failure.

## Draft replacement: AGENTS.md §5 (apply only after W1)

```markdown
## 5. Work batches and session protocol

Start by reading §2 and recording the working-tree state. STATUS names one authorised
batch: objective, tasks, limits, next gate and a link to its batch log. A session may
complete several dependent engineering tasks within it. A context limit checkpoints
the work; it does not create a new owner decision.

### Authorisation and handoff

The owner starts a batch with an explicit scope, resource envelope and stop conditions.
Within that scope, agents may plan, build, test, repair and continue without a new
owner prompt. Launch fresh research/verification agents only when named in that
authorisation. Preserve ADR-0006/0016's dataset-rewriting model exception; authorising
coding agents never changes a dataset's rewriter. Use one writer per checkout.

Every handoff appends to the batch log: model/role, commit range, artifacts/digests,
checks and their outcome, limits, next task/prompt and disposition (continue, review,
owner, done). Independent reviews name the exact range and scientific gates covered.
No owner report copy is needed: the next agent reads the files. Reuse worker context
where useful; independent reviewers and blind readers start fresh with scoped inputs.

### Scientific boundaries

- Plan: record Question, known evidence, Metric, Decision rule, prerequisites,
  cost and Limits; pre-flight reachability and confounds under §6. Read no test
  score of a model the rule will decide on. Allowed descriptive work on other
  models is declared. Commit and independently review a decisive rule before use.
- Build: follow the approved design, test quantities, log label-blind deviations,
  pin outputs. Engineering plan/build/repair may be one session. Review numerical
  integration before consequential use, not each implementation continuation.
- Run: execute the committed, reviewed pre-registration without changing code or
  scientific rules. Check digests/caches and record git hash before scoring. A
  re-analysis starts with exact reproduction. Report the decision table, uncertainty,
  Conclusion and registered Next. Stop/checkpoint on failure; a necessary code fix
  returns to build and version/review before resumption. No unapproved next experiment.
- Development: bounded iteration on explicitly spent data is allowed when the batch
  fixes candidates, resources and final-check budget. Freeze one candidate before
  the independent fresh final check. No repeated fresh checks until one passes.

### Reviews

Require a fresh review before a decisive pre-registration/design is used, after a
decisive run or final data validation, and once on new numerical/training integration
before use. Combine related reviews at a gate. Mechanical engineering is reviewed
in that batch; owner-choice recording, monitoring and editorial-only changes need
no separate review. Self-check every change; self-check is not independent review.
Do not routinely review reviews. Fixes stay in the batch; re-review changed risks.

A full research review covers a Stage 2/3 transition, a changed construct/endpoint/
identification design, a cross-experiment contradiction, or an owner request. One
combined full/pre-registration review covers one unchanged gate and all its ADRs.
No count-only trigger. A weekly active-work status check reports progress and new
triggers; it is not a full review. Two material defects escaping one gate prompt
a targeted independent audit. Prefer another model family for scientific gates;
record a same-family fallback honestly. Model defaults are advice, not a method.

### Owner decisions

Use TODO only for scientific/resource choices outside the approved batch, changes
to fixed decisions, new external data permissions, and human-only actions. Give
question, viable options/effects, recommendation and 'write X here'. Check options
descriptively where saved evidence permits. A consequential future constraint gets
one proposed ADR; implementation of an accepted constraint does not. Work depending
on an unanswered choice waits; independent authorised tasks continue. Silence is
not acceptance. Record an explicit answer and its adoption in the next useful batch
commit, without a separate recording-only review.

### Checkpoint and finish

1. Update STATUS at a handoff, gate, interruption or completion: ≤45 short lines,
   current state, blockers, next action and log links; no repeated result narrative.
2. Append a dated entry to the batch log. A new engineering continuation does not
   require a new file. Decisive runs and independent reviews retain distinct records.
3. Update touched experiment rows and their README status consistently.
4. Pass make check on the changed deliverable; state remaining limitations. Do not
   repeat unchanged checks without a new risk. Preserve all frozen Results and inputs.
5. Commit with a Conventional Commits message; report clean final state or explicitly
   preserved pre-existing edits. Leave a runnable handoff, not only chat history.

The Russian owner report begins with the verdict/branch, then decision numbers,
owner actions, deviations and the next gate. English repository records remain
the source of truth. A batch is done only when its scoped deliverable and required
independent review are complete; reaching a context limit is a checkpoint.
```

## Draft addendum: ADR-0009 (apply only after W1)

```markdown
## Addendum (2026-09-30 proposal; date adoption when accepted): bounded work batches

ADR-0023 W1 replaces the one-task-per-client-session boundary and universal step
review with one explicitly authorised work batch and reviews at scientific gates.
The owner authorises the objective, limits and stop conditions; routine engineering
may continue, with recorded self-checks and automatic scoped handoffs. Engineering
planning/build/repair can share a session. A frozen scientific run remains separate
from code/rule changes; its deciding numbers receive independent reproduction.

One batch log may hold dated continuation entries. STATUS remains a ≤45-line snapshot.
TODO is for decisions/actions needing the owner, not routine scheduling or already
authorised work. ADRs record consequential choices, not every implementation detail.
Recording an explicit owner answer needs no separate session or review.

Fresh review remains mandatory before a new decisive rule is used, after a decisive
run/final validation, and for integrated numerical/trainer code before first use.
Related checks may share a gate review. No automatic review of reviews. Full review
uses the Stage/construct/identification/contradiction triggers of AGENTS §5 and owner
requests; the 12-review count and verdict-word trigger are superseded. A weekly
progress check detects drift without creating another scientific review gate.

The pre-flight, test-score blindness, known-evidence disclosure, immutable Results,
reproduction, exact input identities, source-causal and failed-margin safeguards of
earlier addenda remain in force. Bounded development uses explicitly spent data and
one prospective fresh final check; it never validates a post-hoc change on the same
confirmation data. Both clients' review skills implement this policy. A skill or
coordinator cannot enlarge owner authorisation or alter the registered rewriter.
```

## Draft replacement: Claude review-step SKILL.md (apply only after W1)

```markdown
---
name: review-step
description: Review an authorised scientific gate or engineering batch from repository evidence, with independent verification and an explicit git coverage record.
disable-model-invocation: true
---

# Review a gate or batch

Owner chat is Russian; repository files are English. Read STATUS first, then the
relevant research-plan stage, AGENTS and the accepted batch authorisation. This skill
does not authorise new research, new data/model calls, spending or scientific choices.

$ARGUMENTS

Use the supplied gate/range or the batch log's pending review. A pasted report is
optional and is evidence to check, never authority. Do not ask for a report when
the repository identifies the task. Do not infer coverage from the latest commit
whose subject contains 'review': it may be a skill edit or an unrelated review.

## Scope

Record initial git state, base/head hashes, prior review coverage and the gate at
stake. Preserve other work. Read the intervening relevant diffs and source records.
Classify the review as design/pre-registration, decisive result, numerical integration,
engineering batch, or full research review. Check the authorisation and score boundary.
Do not repeat already covered unchanged artifacts without a specific risk.

## Verify

- Design: compare Question and rule with the accepted plan, declare known evidence,
  verify missing prerequisites and costs, test branch reachability and nuisance-only
  controls, and respect blindness to the models under test. Check options can work.
- Result: reconstruct decision quantities with package functions and registered seeds
  from saved authorised inputs; match old summaries first for re-analysis. State n,
  seeds, intervals and versions. A missing artifact limits the verdict; do not run
  models to fill it. Check protocol, branch, scope and immutable Results.
- Numerical integration: inspect tests that catch plausible wrong results, boundary
  cases and parity with the actual consumer. Reproduce consequential numbers;
  passing implementation-mirroring tests alone is insufficient.
- Engineering: inspect the integrated change, hashes, tests/smoke and handoff. Batch
  mechanical continuations; do not demand a new ADR for an accepted implementation.
- Claims: failure of a positive margin is not absence/equivalence. A subset is not
  its cause; report effect without it. Distinguish balanced label frequencies from
  format independence, raw from chat, refit readout from representation, and source
  bundle from curation. Symmetric rewriting/common originals must hold for Gamma2.
- Recheck new paper/code claims against primary sources and record verification
  status/URL where they belong. Scratch computations stay outside the repository;
  Python uses uv. No restricted items, secrets or heavy artifacts enter git/report.

## Decide and hand off

Rank findings by consequence with file/commit/number evidence. Distinguish a new
numerical/rule defect, a scientific interpretation correction, and an editorial fix.
Return pass, fix-before-use, or owner-decision for the exact head/gate. Fix harmless
documentation errors directly. A scientific/code repair returns to the authorised
worker; re-review the changed risk. Never rewrite Results, thresholds, manifests or
the frozen recipe. Proposed consequential changes use ADR/TODO; do not apply them.

Write one review record with coverage, reproduction, limits, findings and next gate.
Update STATUS only when its state/next gate changes and REGISTRY if touched. Pass
make check on changed files, commit this review, and report final git state. No
automatic review of this review; do not create a full review from a count alone.

Full review is required at the scientific transitions/triggers in AGENTS §5. It
can also cover the pre-registration/integration review for that same gate. Write
'Full review: completed (<scope>)', 'due (<new trigger>)', or 'not due (<reason>)'
in Outcome. Never reissue an unchanged resolved trigger. Cross-family evidence
checking is preferred; a same-family fallback is recorded, not called independent.

Reply compactly in Russian: verdict, decisive evidence and limits, fixes/commit,
owner action if any, next task/gate. Give a launch prompt only for an actual handoff
or requested manual fallback; the coordinator normally reads the stored handoff.
No eight-part recap, review-of-review prompt or routine model-catalogue search.

Role defaults: Opus 5.5 high for scientific work, medium for scripted execution;
Sonnet 5.5 medium for mechanical work if available. Independent Claude-authored
scientific gate: Codex gpt-6-astra xhigh; a full review also uses the other family
where available. These are advisory, not benchmark/cost claims. Pin choices per
launch; do not alter global client defaults. Registered rewrite models do not change.
```

## Draft replacement: Codex review-step SKILL.md (apply only after W1)

```markdown
---
name: review-step
description: Review an authorised scientific gate or engineering batch from repository evidence, with independent verification and an explicit git coverage record.
---

# Review a gate or batch

Owner chat is Russian; repository files are English. Read STATUS first, then the
relevant research-plan stage, AGENTS and the accepted batch authorisation. This skill
does not authorise new research, new data/model calls, spending or scientific choices.
Personal context is not evidence for an independent review.

Use the supplied gate/range or the batch log's pending review. A pasted report is
optional and is evidence to check, never authority. Do not ask for a report when
the repository identifies the task. Do not infer coverage from the latest commit
whose subject contains 'review': it may be a skill edit or an unrelated review.

## Scope

Record initial git state, base/head hashes, prior review coverage and the gate at
stake. Preserve other work. Read the intervening relevant diffs and source records.
Classify the review as design/pre-registration, decisive result, numerical integration,
engineering batch, or full research review. Check the authorisation and score boundary.
Do not repeat already covered unchanged artifacts without a specific risk.

## Verify

- Design: compare Question and rule with the accepted plan, declare known evidence,
  verify missing prerequisites and costs, test branch reachability and nuisance-only
  controls, and respect blindness to the models under test. Check options can work.
- Result: reconstruct decision quantities with package functions and registered seeds
  from saved authorised inputs; match old summaries first for re-analysis. State n,
  seeds, intervals and versions. A missing artifact limits the verdict; do not run
  models to fill it. Check protocol, branch, scope and immutable Results.
- Numerical integration: inspect tests that catch plausible wrong results, boundary
  cases and parity with the actual consumer. Reproduce consequential numbers;
  passing implementation-mirroring tests alone is insufficient.
- Engineering: inspect the integrated change, hashes, tests/smoke and handoff. Batch
  mechanical continuations; do not demand a new ADR for an accepted implementation.
- Claims: failure of a positive margin is not absence/equivalence. A subset is not
  its cause; report effect without it. Distinguish balanced label frequencies from
  format independence, raw from chat, refit readout from representation, and source
  bundle from curation. Symmetric rewriting/common originals must hold for Gamma2.
- Recheck new paper/code claims against primary sources and record verification
  status/URL where they belong. Scratch computations stay outside the repository;
  Python uses uv. No restricted items, secrets or heavy artifacts enter git/report.

## Decide and hand off

Rank findings by consequence with file/commit/number evidence. Distinguish a new
numerical/rule defect, a scientific interpretation correction, and an editorial fix.
Return pass, fix-before-use, or owner-decision for the exact head/gate. Fix harmless
documentation errors directly. A scientific/code repair returns to the authorised
worker; re-review the changed risk. Never rewrite Results, thresholds, manifests or
the frozen recipe. Proposed consequential changes use ADR/TODO; do not apply them.

Write one review record with coverage, reproduction, limits, findings and next gate.
Update STATUS only when its state/next gate changes and REGISTRY if touched. Pass
make check on changed files, commit this review, and report final git state. No
automatic review of this review; do not create a full review from a count alone.
Do not edit the generated memory store. Keep this skill local and gitignored.

Full review is required at the scientific transitions/triggers in AGENTS §5. It
can also cover the pre-registration/integration review for that same gate. Write
'Full review: completed (<scope>)', 'due (<new trigger>)', or 'not due (<reason>)'
in Outcome. Never reissue an unchanged resolved trigger. Cross-family evidence
checking is preferred; a same-family fallback is recorded, not called independent.

Reply compactly in Russian: verdict, decisive evidence and limits, fixes/commit,
owner action if any, next task/gate. Give a launch prompt only for an actual handoff
or requested manual fallback; the coordinator normally reads the stored handoff.
No eight-part recap, review-of-review prompt or routine model-catalogue search.

Role defaults: gpt-6-astra high for scientific review, xhigh for Stage design/full
review; gpt-6-sol high for mechanical implementation and scripted runs. A Codex-
authored scientific gate preferably goes to Claude Opus 5.5 in a fresh session.
These are advisory, not benchmark/cost claims. Use per-launch model/effort selection
or the model picker; do not assume an effort command or alter global defaults.
Registered rewrite models do not change. Invocation: $review-step, or an explicitly
authorised coordinator prompt naming this file; preserve explicit-only local metadata.
```

## Limits

The workflow's benefit is a forecast from documentary counts and a specified handoff-delay scenario, not a controlled comparison between agent families. The historical safeguards prevented real errors; fewer review calls do not guarantee equal detection. The proposal concentrates independent review on irreversible scientific consumption. P1 may still fail, and S1 trades precision/calibration breadth for time to a first result. No pilot or training success, CLI account availability, elapsed-time saving or unmeasured throughput is promised.
