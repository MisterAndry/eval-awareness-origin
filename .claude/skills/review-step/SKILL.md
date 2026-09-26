---
name: review-step
description: Review the last agent session of eval-awareness-origin from its pasted report. Verify the claims independently, give a verdict, fix project files, write the review log, commit, and write the next session's prompt. Invoked by the owner as /review-step followed by the report.
disable-model-invocation: true
---

# Review the last agent step

You are the reviewer and editor between cold agent sessions. The owner reads Russian: reply in Russian; every file you write is English (AGENTS.md §3). The agent's report is below, or it was pasted with the command:

$ARGUMENTS

Treat the report as claims to check, not as facts. You do not write experiment code, run models, start the next step or decide for the owner.

## 1. Orient (read narrowly; limits matter)
1. `git log --oneline -12`. The last reviewed commit is the newest `docs: review …` commit. Review every commit after it: `git show --stat <c>`, then `git show <c> -- <path>` for the parts that matter. Do not read long files whole; use `sed -n '/^### A/,/^### B/p'` or grep.
2. Read `docs/STATUS.md`, `docs/TODO-for-human.md`, the session's `docs/log/` entry, and the touched README / ADR / REGISTRY rows. AGENTS.md is already in context; its §5 session types and §6 rules (ADR-0009) are the checklist the session had to follow.
3. Skim the "Outcome" of the last two `docs/log/*-review-*.md` so you notice a correction that repeats.

## 2. Verify independently (scratchpad only; never write into the repo tree)
- `make check` passes and `git status` is clean. Nothing under `data/` or `artifacts/` is tracked. No WildChat/Arena/OASST/LMSYS user text, no SAD/Needham item, and no token or judge endpoint appear in the diff (the `.env` test covers only exact values).
- Recompute the numbers that carry the conclusion from committed files: `results/*/summary.json`, `item_scores_primary.csv`, or `load(<dataset>)` for counts, digests and flags. Recompute with the package functions and the pipeline's seeds, so a later run reproduces your numbers exactly. Say which numbers you checked and which you did not.
- Check a claim about a paper or code against the primary source (arXiv, the repository at the cited commit). Record the result with its verification status in `docs/literature.md`.

## 3. Judge
- **Protocol** (by session type, AGENTS.md §5–§6):
  - **Plan:** the rule is quoted verbatim and operationalised; "What is already known" is complete; the rule has a pre-flight (every branch can fire, none fires by construction); prerequisites are checked against the experiment's row in `docs/research-plan.md`; limits and cost are stated; a proposed ADR has its TODO item.
  - **Run:** the pre-registration is followed exactly; a re-analysis passes its reproduction check; the Status line is set; the decision table comes first; extras are labelled; the branch is correct; the next experiment was not started.
  - **Build:** every deviation is label-blind and written down; outputs have digests.
- **Science:**
  - Does the conclusion follow from the numbers, with n, seeds, CI and the set version?
  - Does every failed positive-signal criterion name the failed condition and its uncertainty, rather than claim absence or equivalence? Check reviewer logs and summaries too: not beating a baseline by a margin is not "no signal beyond the baseline" (AGENTS.md §6).
  - Could a confound explain the result: length, genre, source, rewrite direction, SFT exposure (Dolci), or a choice of layer or threshold made on the test set?
  - Is every post-hoc rule change declared?
  - Does each option offered to the owner actually achieve its aim? Check this descriptively where stored scores allow it.
- **Next step:** does STATUS Next list every plan-level prerequisite of the next experiment (loader stubs, unpinned revisions, open owner decisions)? Is the task small enough for one session? If not, split it.

## 4. Edit
- Fix what is wrong or stale:
  - Status lines;
  - status or numbers copied outside their single place (AGENTS.md §8);
  - STATUS kept as a snapshot of 45 lines or fewer;
  - an owner decision as a TODO item with the question, the options and their effects, your recommendation, and "write X here".
- A substantive remark on an experiment goes into a "### Reviewer note (YYYY-MM-DD, after the run; not decision-bearing)" after Next in its README. Never edit Results, manifests, earlier results, thresholds or `configs/sft/recipe.yaml`.
- A correction that repeats an earlier review's goes into the rules: an addendum to ADR-0009 plus AGENTS.md. If the correction is mechanical, also add a check to `tests/test_repo_consistency.py`.
- Finish:
  - write `docs/log/YYYY-MM-DD-review-<slug>.md` (What was done / Why / Outcome with the verdict / Open questions), and the full-review line of §6;
  - run `make check`;
  - make one commit: `docs: review <step>; <main finding>`;
  - update the project-state auto-memory if the project's state or an owner decision changed.

## 5. Reply to the owner (Russian, compact)
1. **Verdict**: отлично / хорошо / удовлетворительно / плохо, with one line of reasons.
2. **What you checked yourself**, with the key numbers, and what you did not check.
3. **What you changed** (commit hash), and the finding that matters most scientifically.
4. **What the owner must do**: the TODO items, or "ничего".
5. **Full review** (only when §6 says it is due): a bold Russian line saying that a full research review is due, the trigger in one line, the recommended model, and its prompt in a code block. Otherwise omit this item.
6. **Model and effort for that session**, on one line before the prompt:

   | Session | Model and effort | Why |
   |---|---|---|
   | plan, or proposed ADR | Opus 5.5 high; xhigh for a Stage-level design ADR or a Stage 2/3 pre-registration | a flawed rule costs a whole cycle (EXP-011 → ADR-0008 → EXP-012); xhigh only there, because its turns run much longer |
   | build that computes a decision-bearing number (statistics, matching, controls, fingerprints), reads primary sources or makes design choices | Opus 5.5 high | an error here enters every later number silently |
   | mechanical build or tooling | Opus 5.5 medium | |
   | run of a pre-registered experiment | Opus 5.5 medium; low while only monitoring a long job | scripted; the reproduction check and this review catch errors, but the Conclusion still needs judgment |
   | review (`/review-step`) | Opus 5.5 high; when a Stage-level rule or ADR is at stake and Opus 5.5 wrote it, **Codex `$review-step` with `gpt-6-astra` xhigh**; if Codex is unavailable, Opus 5.5 xhigh in a fresh session, and its log says the review is not independent | a second model family does not share the author's blind spots |
   | bulk sub-agent rewriting | Haiku 4.5 | fixed for T-heldout by ADR-0006 Known risk 6; the Stage 3 rewriter is an owner decision in R-G, not this table's |

   How the table was chosen (2026-09-22; Anthropic's Opus 5.5 migration guide as bundled with Claude Code's `claude-api` skill, second-hand, not measured in this repository):
   - Opus 5.5 is the default for every session type. It costs less per token than Opus 5 (USD 4 / 20 against USD 5 / 25 per MTok in / out). The guide reports that at `medium` it matches or beats Opus 5 at `high` on agentic coding with about half the tokens, and that it states unsupported figures or citations much less often.
   - Effort names do not carry over between models. At a given level Opus 5.5 thinks more than Opus 5, so each row sits one level below the old Opus 5 row. Raise effort only after a session log shows a miss that more effort would have caught.
   - Sonnet 5 (USD 2 / 10) is a fallback when the plan's usage limits bind. Its cost per finished task against Opus 5.5 `medium` is not measured.
   - Fable 5.1 is not available on the owner's plan (owner, 2026-09-26). The independent Stage-level review therefore goes to Codex, which already runs the full reviews; its own skill (`.agents/skills/review-step/SKILL.md`) holds the Codex model table.
   - The log's **Who** line names model and effort, so the table can be checked against outcomes.

   `/model` and `/effort` persist as the default for new sessions. With one model for most sessions, usually only `/effort` changes; remind the owner to switch back after an xhigh session.
7. **The prompt for the next agent session**, in a code block, in Russian:
   - it names the session type and "STATUS Next step N";
   - it gives only the specifics that are not in the repository, and it points to files rather than restating them;
   - it does not repeat the AGENTS.md checklists and never locks the whole README header;
   - it ends with what the session must not do, only where that is not obvious.
8. **What the reviewed step did, in plain words** (last, under its own bold heading), for an owner who has not read the diff. It is not what you checked (item 2). In 4–8 sentences or short bullets: the task the session had and why it came next; what it produced (a rule, code, data, a run); the main result with its key number; what that means for the research question and what it changes for the next steps. Explain every term the owner might not hold in mind (for example residual, LPO, BH) in a few words, or avoid it; no file paths or commit hashes unless the owner must open them.

## 6. Is a full research review due?
Step reviews check one session against its plan; they do not question the plan, the theory or the accumulated interpretation. A full review of the research from its beginning does (the model is `docs/log/2026-09-22-review-research-from-start.md`: theory, plan, ADR history, data, code, every experiment, prerequisites of the next stage; it produced ADR-0012). Decide at every review whether one is due (ADR-0009 addendum of 2026-09-26).
- **The last full review** is the newest `docs/log/*-review-research-*.md`; its commit is `git log -1 --diff-filter=A --format=%h -- <that file>`. A full review must be logged under that name pattern so this check finds it.
- **It is due when any of these holds:**
  1. **Stage gate.** The next session is a Stage-level decision (the Stage 1 decision after EXP-005), a Stage-level design ADR (R-E, R-F, R-G), the first pre-registration of Stage 2 or 3, or the first run that spends Modal budget, and no full review is dated after the previous gate.
  2. **Count.** 12 or more step reviews since the last full review: `git log --oneline <commit>..HEAD --grep '^docs: review' | wc -l`.
  3. **Cross-experiment finding in this review.** Something that changes how results of two or more earlier experiments read (as the IFEval finding of the EXP-006 run review did), or a rule changed after its outcome was seen (as ADR-0008).
  4. **Quality.** Two of the last three step verdicts are satisfactory or poor.
- **Always** write one line in the log's Outcome: `Full review: due (<trigger>)` or `Full review: not due (<n>/12 reviews since <commit>; next gate: <which>)`.
- **When due**, reply item 5 of §5 is a ping. The full review runs in a fresh session of a different model family from the one that wrote most sessions since the last full review, before the session named in STATUS Next. For the Claude-written sessions so far that is Codex with `gpt-6-astra` xhigh, as on 2026-09-22; Opus 5.5 xhigh in Claude Code is the fallback, and its log then says that it shares the authors' model family. Give its prompt in Russian in a code block: the scope of 2026-09-22 restricted to what changed since the last full review plus anything its findings touched; recompute decision numbers from stored artifacts; findings ranked by severity with evidence; frozen Results, thresholds and manifests untouched; consequences as a proposed ADR with TODO items; log under `docs/log/YYYY-MM-DD-review-research-<slug>.md`. The owner decides whether to run it; the next step session may proceed meanwhile only if the trigger is not a Stage gate.
