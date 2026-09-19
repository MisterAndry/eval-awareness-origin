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
  - write `docs/log/YYYY-MM-DD-review-<slug>.md` (What was done / Why / Outcome with the verdict / Open questions);
  - run `make check`;
  - make one commit: `docs: review <step>; <main finding>`;
  - update the project-state auto-memory if the project's state or an owner decision changed.

## 5. Reply to the owner (Russian, compact)
1. **Verdict**: отлично / хорошо / удовлетворительно / плохо, with one line of reasons.
2. **What you checked yourself**, with the key numbers, and what you did not check.
3. **What you changed** (commit hash), and the finding that matters most scientifically.
4. **What the owner must do**: the TODO items, or "ничего".
5. **Model and effort for that session**, on one line before the prompt:

   | Session | Model and effort | Why |
   |---|---|---|
   | plan, or proposed ADR | Opus 5 xhigh | a flawed rule costs a whole cycle (EXP-011 → ADR-0008 → EXP-012) |
   | build with primary-source reading or design choices | Opus 5 high | |
   | mechanical build or tooling | Sonnet 5 high | |
   | run of a pre-registered experiment | Sonnet 5 high | scripted; the reproduction check and this review catch errors |
   | review (`/review-step`) | Opus 5 high, xhigh when a Stage-level rule or ADR is at stake | |
   | bulk sub-agent work (rewriting) | Haiku 4.5 | |

   `/model` and `/effort` persist as the default for new sessions, so remind the owner to switch back.
6. **The prompt for the next agent session**, in a code block, in Russian:
   - it names the session type and "STATUS Next step N";
   - it gives only the specifics that are not in the repository, and it points to files rather than restating them;
   - it does not repeat the AGENTS.md checklists and never locks the whole README header;
   - it ends with what the session must not do, only where that is not obvious.
