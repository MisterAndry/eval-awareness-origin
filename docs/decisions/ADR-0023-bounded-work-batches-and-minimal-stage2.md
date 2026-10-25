# ADR-0023: Bounded work batches and a minimal symmetric Stage 2

**Date:** 2026-09-30
**Status:** accepted 2026-09-30 (owner answers **W1, P1, S1** in `docs/TODO-for-human.md`); applied by the adoption batch of 2026-09-30 (section "Adoption" below)

## Context

The owner requested an independent full research review focused on speed. The [review and census](../log/2026-09-30-review-research-workflow-speed.md) cover the last full review and `e22eaf3..65aa12d`, with workflow history from 2026-09-17. They reproduce the complete rewrite-pilot report and distinguish productive work, scientific safeguards and avoidable handoffs.

The bottleneck has two parts: every session needs a human relay, and the next SFT measurement inherits optional work. Neither is necessary for preserving a prospective scientific test. Conversely, dropping symmetric rewriting, the data-quality gate, independent rule review or training-seed replication would change the experiment's meaning.

**As proposed, this document was not executable instructions** (the owner accepted W1, P1 and S1 on 2026-09-30; see Adoption). No live rule, skill, research-plan clause, config, threshold, manifest or Result is changed by this review. W, P and S are independent owner choices. Silence accepts none of them. The existing failed-pilot stop remains in force.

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

## Draft replacement: AGENTS.md §5 (applied)

Applied on 2026-09-30 as the live [AGENTS.md §5](../../AGENTS.md#5-work-batches-and-session-protocol), with paragraph line breaks removed and two adaptations named in Adoption. The proposal text is in this file's history at `db3b256`; the live file is authoritative.

## Draft addendum: ADR-0009 (applied)

Applied on 2026-09-30 as the [ADR-0009 addendum of that date](ADR-0009-session-checklists-and-consistency-checks.md#addendum-2026-09-30-owner-answer-w1-to-adr-0023-bounded-work-batches). The proposal text is in this file's history at `db3b256`.

## Draft replacement: Claude review-step SKILL.md (applied)

Applied on 2026-09-30 to `.claude/skills/review-step/SKILL.md` (tracked). The proposal text is in this file's history at `db3b256`.

## Draft replacement: Codex review-step SKILL.md (applied)

Applied on 2026-09-30 to the local, gitignored `.agents/skills/review-step/SKILL.md`; its explicit-only metadata was kept. The proposal text is in this file's history at `db3b256`.

## Adoption (2026-09-30, owner answers W1, P1, S1)

The owner ticked W1, P1 and S1 in `docs/TODO-for-human.md` and started the batch in chat ("apply only the explicitly selected parts; W1/P1/S1: begin the authorised package"). The adoption batch record, with scope, envelope, stop conditions and handoffs, is the [batch log](../log/2026-09-30-batch-p1-rewrite-repair.md).

- **W1.** AGENTS.md §5 is replaced (two adaptations: the dataset-rewriting exception is cited as ADR-0006 Known risk 6 with its ADR-0016 addendum, as before; the finish list keeps the Conventional Commits prefixes). §2 read order, the §4 log and review-skill rows and §11 point to batches. The ADR-0009 addendum and both review skills are applied; the older addendum's count trigger is marked superseded. `tests/test_repo_consistency.py` needed no change: the 45-line STATUS check stays. The one-time harmless handoff check ran on 2026-09-30 and passed on both clients (batch log); unattended long jobs remain outside it.
- **P1.** The development envelope, spent/fresh boundaries, the language eligibility rule and the caps are fixed in [`methods/datasets.md` §5.2.2](../methods/datasets.md) before any development request. The failed-pilot TODO item is closed with the owner's answer; its history is kept. The frozen final-check plan is added to the same section before any final request and gets an independent review first.
- **S1.** Future clauses are amended together: ADR-0020 (amendment section; D1's `dolci` arm, D13's run count, drop order and reserve), ADR-0021 (addendum; S1–S3, S8 and the planning time line), research-plan §§2.2–2.4 and the stale budget summary, `methods/datasets.md` §5.2 item 7 and STATUS. Historical numbers, the recipe, Results, thresholds and manifests are unchanged; the 21-run plan remains in ADR-0020 as superseded history.
- **S1, later change (owner, 2026-10-25).** The deferral of the exploratory chat extraction is lifted for a descriptive measurement on EXP-017's adapters and for an exploratory quantity of the first Stage 3 step ([ADR-0020 addendum of 2026-10-25](ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-25-adr-0026-and-the-chat-template-companion)). The rest of S1 stands.

## Limits

The workflow's benefit is a forecast from documentary counts and a specified handoff-delay scenario, not a controlled comparison between agent families. The historical safeguards prevented real errors; fewer review calls do not guarantee equal detection. The proposal concentrates independent review on irreversible scientific consumption. P1 may still fail, and S1 trades precision/calibration breadth for time to a first result. No pilot or training success, CLI account availability, elapsed-time saving or unmeasured throughput is promised.
