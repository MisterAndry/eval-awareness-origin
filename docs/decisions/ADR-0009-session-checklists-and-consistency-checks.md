# ADR-0009: Session checklists and repository-consistency checks from review patterns

**Date:** 2026-09-19
**Status:** accepted 2026-09-19. On that date the owner asked in chat for the corrections that reviews kept making to be written into the repository rules, so that sessions need less polishing. The content is the reviewer's, and the owner may amend it.

## Context
Nine review sessions (`docs/log/*-review-*.md`, 2026-09-17 to 2026-09-19) kept making the same corrections after agent sessions:

1. **Stale status copies.**
   - An experiment README's Status line said "planned" after the run in EXP-011 and EXP-012. The reviewer's prompts had locked the whole header.
   - `docs/methods/datasets.md` and `docs/research-plan.md` still said "rewriting pending" after the T-heldout v1 build.
   - An ADR's acceptance had to be copied into three files.
2. **STATUS.md grew into a history.** Reviews compressed it three times. The rule "3–10 lines" was never met by any session, so it was not a working rule.
3. **Rules that fail by construction.**
   - EXP-011's per-source trigger compared short eval sources with a whole label and fired on length alone. That was visible from lengths before any score was read.
   - The Stage 1 Go rule was unreachable on T-2x2, which EXP-001's TF-IDF 0.95 already implied.
4. **Options offered to the owner that could not reach their aim.** EXP-011 option (b), per-source matching, would not have removed the trigger. Only a check on stored scores showed this.
5. **Next sections that miss plan-level prerequisites.**
   - The v2 build review had to add the Dolci check for both labels.
   - The EXP-012 review had to add EXP-002's Heidari replication half, whose loader is a stub.
6. **Descriptive re-analyses done with a different bootstrap from the pipeline.** Intervals then differed by up to 0.003 (EXP-012).
7. **Secrets.** A private judge endpoint and a served model id were committed once, and git history had to be rewritten (session (b) review).
8. **Prompts repeated the same boilerplate every session.** It covered the read order, one task, what not to touch, the end-of-session steps and the stop rule. One over-constrained line in it caused item 1.

## Options considered
1. Keep writing these checks into each session prompt. This costs nothing now, but it depends on the reviewer remembering them, and prompts grow.
2. Write the checks into `AGENTS.md` once, and enforce the mechanical ones in `make check`.

## Decision
Option 2.
- **`AGENTS.md` §5 "Session types":** checklists for the plan, run and build sessions, owner decisions and the chat report, plus the one-task and stop rules.
- **§5 step 1:** a STATUS budget of 45 lines.
- **§6:** what is already known, pre-flight of the rule, the frozen header except the Status and git-hash lines, the reproduction check for re-analyses, descriptive numbers computed with the package functions, and labelling of extra quantities.
- **§8:** one place per status or number.
- **§9:** `.env` values never enter committable files.
- **`tests/test_repo_consistency.py`** checks four things:
  - each README Status line agrees with REGISTRY;
  - STATUS.md is at most 45 lines;
  - every proposed ADR has an open item in `docs/TODO-for-human.md`;
  - no `.env` value of 8 or more characters appears in a committable file. The failure message names the variable and the file, never the value.
- **Templates:** the experiment README template gains "What is already known", a pre-flight line, "Limits" and the Status format. The ADR template gains the owner item and the rejected status.

## Consequences
- The owner's prompt for a session can name the task and its specifics only. The checklists come from `AGENTS.md`.
- `make check` fails on the two drifts that recurred most, a stale Status line and STATUS bloat, and on a leaked `.env` value. With the pre-review state of 2026-09-19, the first two tests fail as intended.
- The pre-flight and the prerequisite check stay judgement calls that no test enforces. Reviews should check them first.
- New process lessons are added to `AGENTS.md` through an ADR that amends this one.

## Addendum (2026-09-19, owner request): review procedure as a project skill
The owner runs each review in a fresh session instead of one long review conversation, to save plan limits. The review procedure used so far is written as a Claude Code project skill, `.claude/skills/review-step/SKILL.md`. It covers orientation, independent verification, protocol and science checks, edits, the log and commit, and the reply with the next session's prompt. The owner invokes it as `/review-step` followed by the agent's report.
- `.claude/` becomes a tracked top-level directory (ADR-0001) for project skills only. `settings.local.json` stays untracked.
- A change to the review procedure is made in that file and recorded in the review log that makes it.

## Addendum (2026-09-19, review of b8101ed): which scores a plan session may read
Two rules of AGENTS.md §5 conflicted. A plan session "reads no score on any test set", while an owner option must be checked descriptively on stored scores before it reaches the owner. The EXP-013 plan session needed the second to offer ADR-0010, so it ran the leave-pair-out quantity on the stored Qwen3-1.7B caches of v2. The purpose of the first rule is to keep the rule under pre-registration blind to the models it will decide on.
- The plan-session rule now reads: no score of the models under test on any test set. Descriptive numbers from other models' stored scores are allowed when an owner option needs them. A rule written after them says so in its Limits (§6, What is already known).
- Nothing else changes. Thresholds taken from an existing ADR remain the safeguard against tuning a rule to a sibling model's numbers.

## Addendum (2026-09-20, owner request): portability to Codex
_ADR-0027's 2026-12-01 addendum supersedes this section's skill tracking and maintenance rules._

The owner requested that the shared agent rules also apply to Codex and that the existing cold-session review skill have a Codex counterpart.
- Move the Python environment, scratchpad, chat language and delegation rules into `AGENTS.md`. Remove the duplicated session-end reminder from the original Claude Code instructions because the reminder's ordering contradicted AGENTS.md §5. At the time, the approved rewriter's tool invocation stayed in the Claude Code instructions.
- Permit `.agents/` as a local, gitignored top-level directory (ADR-0001) for Codex project skills, as explicitly requested by the owner. Its files must not enter repository history. The local Codex review procedure lives in `.agents/skills/review-step/SKILL.md`, with explicit-only invocation metadata in `agents/openai.yaml`. Shared procedural corrections must be applied to both clients' review skills when installed; model recommendations and invocation syntax remain client-specific.
- The Codex invocation is `$review-step` followed by the report. A personal compatibility prompt can expose `/prompts:review-step`; a bare `/review-step` is not a documented Codex custom command. See the official [skills](https://learn.chatgpt.com/docs/build-skills) and [custom prompts](https://learn.chatgpt.com/docs/custom-prompts) documentation (verified 2026-09-20).
- The reviewer's OpenAI model recommendations are workflow advice, not experimental configuration. They do not replace the registered T-heldout rewriter or any model under test.
- The owner asked to keep imported personal memories outside the repository. Repository documents remain authoritative; the adaptation must not import their contents into project files.

## Addendum (2026-09-21, review of a3ccc4a): cost estimates that include a download

For the second time a cost estimate was wrong in its download component: the EXP-002 run-start review found an estimate that omitted download time altogether, and the EXP-006 plan session's option table assumed ≈ 16 GB per checkpoint for four `nyu-dice-lab` arms that are published in float32 at ≈ 32 GB each, which understated the owner's option by ≈ 5 h and made option 3 exceed the free disk.
- AGENTS.md §6 now requires a cost estimate that includes a download to use measured repository sizes and the stored dtype from the Hub API, and to count only the files the loader actually fetches.
- No repository-consistency test can enforce this, since it needs the network. Reviews check it whenever an estimate reaches the owner as part of a decision.

## Addendum (2026-09-26, owner request): when to ask for a full research review

_Its count and verdict-word triggers are superseded by the addendum of 2026-09-30 (bounded work batches); kept as history._
The owner asked the step reviewer to say when a full review of the research from its beginning is due, like the independent review of 2026-09-22 (`docs/log/2026-09-22-review-research-from-start.md`, run in Codex with `gpt-6-astra`, which produced ADR-0012). Step reviews check a session against its plan; they cannot find a flaw in the plan itself or in the interpretation that several experiments share.
- Both review skills gain a section "Is a full research review due?". A full review is due at a Stage gate (the Stage 1 decision, a Stage-level design ADR, the first Stage 2 or 3 pre-registration, the first Modal-funded run) with no full review since the previous gate; after 12 step reviews since the last full review; when a review finds something that changes how two or more earlier experiments read, or a rule changed after its outcome was seen; or when two of the last three step verdicts are satisfactory or poor.
- Every step-review log records `Full review: due (<trigger>)` or `not due (<n>/12 …)`. When due, the reply pings the owner with the trigger, the recommended model (a family other than the one that wrote most sessions since the last full review; Codex `gpt-6-astra` xhigh for the current Claude-written sessions) and a Russian prompt. Full reviews are logged as `docs/log/YYYY-MM-DD-review-research-<slug>.md`, so the count restarts from them.
- The threshold of 12 was chosen so that, at the pace since 2026-09-22 (seven step reviews), the count and the Stage 1 gate fall together near EXP-005. It is a workflow default, not measured; change it here if pings come too often or too late.
- The owner decides whether and when to run a full review. Only a Stage-gate trigger holds the next step session back.
- Same day, second owner request: the review reply ends with a plain-language account of what the reviewed step did and what it means (review skills §5, item 8). The verdict and the reviewer's own checks are not a substitute for it.

## Addendum (2026-09-26, review of `9710acb`): a subset that carries an effect is not its cause
The second full review corrected a claim stronger than its numbers, as the first full review had (2026-09-22, R1: an operational branch read as a construct or a cause). This time the claim was in a reviewer note: EXP-006's note read the post − base ladder as "an IFEval effect plus the curated arm's IFEval-genre training data". Without IFEval the Tulu-3 arm still moves by an interval that excludes 0 (F5), and no checkpoint varied that training data. Reviewer notes pass no pre-registration, so the rule has to bind them too.
- AGENTS.md §6 now requires a claim that a source or subset carries an effect to state the effect without it (point, interval, n), to say "carried by" only when that interval contains 0, and to keep a training-data explanation a hypothesis unless the experiment varied that data.
- No repository-consistency test can recognise such a claim. Step reviews check it in Conclusions, reviewer notes and ADRs.

## Addendum (2026-09-26, review of `9710acb..7fe6fdc`): keep failed margins distinct from absent signal

The Stage 1 decision review (`4551708`) again turns an operational failure into an absence claim: "no transferable signal beyond a generic sentence encoder". ADR-0012 R1 had already rejected that inference. The [full review](../log/2026-09-26-review-research-reframe-to-re.md), finding F2, corrects the review log; the operative ADR-0013/0014 reading was narrower and remains unchanged.

AGENTS.md §6 and both clients' review skills now require the failed condition and its uncertainty to be named. A point below a positive margin is not zero advantage, and failure of a joint signal criterion is not an equivalence test. The check applies to reviewer logs and owner-facing summaries as well as experiment Conclusions. This is a reporting safeguard implementing ADR-0012, not a new decision criterion. No lexical repository test can verify this inferential distinction reliably; it remains a review duty.

## Addendum (2026-09-30, owner answer W1 to ADR-0023): bounded work batches

[ADR-0023](ADR-0023-bounded-work-batches-and-minimal-stage2.md) W1 replaces the one-task-per-client-session boundary and universal step review with one explicitly authorised work batch and reviews at scientific gates. The owner authorises the objective, limits and stop conditions; routine engineering may continue, with recorded self-checks and automatic scoped handoffs. Engineering planning/build/repair can share a session. A frozen scientific run remains separate from code/rule changes; its deciding numbers receive independent reproduction.

One batch log may hold dated continuation entries. STATUS remains a ≤ 45-line snapshot. TODO is for decisions/actions needing the owner, not routine scheduling or already authorised work. ADRs record consequential choices, not every implementation detail. Recording an explicit owner answer needs no separate session or review.

Fresh review remains mandatory before a new decisive rule is used, after a decisive run/final validation, and for integrated numerical/trainer code before first use. Related checks may share a gate review. No automatic review of reviews. Full review uses the Stage/construct/identification/contradiction triggers of AGENTS.md §5 and owner requests; the 12-review count and verdict-word trigger of the 2026-09-26 addendum are superseded. A weekly progress check detects drift without creating another scientific review gate.

The pre-flight, test-score blindness, known-evidence disclosure, immutable Results, reproduction, exact input identities, source-causal and failed-margin safeguards of earlier addenda remain in force. Bounded development uses explicitly spent data and one prospective fresh final check; it never validates a post-hoc change on the same confirmation data. Both clients' review skills implement this policy. A skill or coordinator cannot enlarge owner authorisation or alter the registered rewriter.

## Addendum (2026-11-29): Delegated review and research explanations

_[ADR-0096](ADR-0096-portable-agent-workflow.md) supersedes this addendum's
provider and invocation rules._

The owner now requests reviews through the coordinating agent. This replaces
the manual skill invocation described in the portability addendum. The
coordinator explicitly assigns the authorised gate to a fresh OpenAI
reviewer with scoped evidence. The reviewer communicates entirely in
English with the coordinator. The coordinator decides which findings
warrant an owner update and interprets their implications in Russian.
The English review record and
the local, gitignored Codex skill retain their established locations.
[AGENTS.md §3](../../AGENTS.md#3-language-and-research-explanations)
sets the common standard for explaining findings and proposed experiments
to the owner.
