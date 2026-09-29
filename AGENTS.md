# AGENTS.md: how to work in this repository

This file is the contract for every agent and human who edits this repository. `CLAUDE.md` imports it. If a rule here conflicts with something you infer from the code, this file wins. If a rule is wrong, change it through an ADR (`docs/decisions/`), not silently.

## 1. What this project is

We ask where *evaluation awareness* in LLMs comes from. The hypothesis is that much of the measurable signal is a distribution-shift artifact (benchmark-canonical format and genre) induced or amplified during SFT. The core experiment is a 2×2 ablation of SFT-data *source* × *format* on OLMo-3-7B with a frozen LoRA recipe, measured by linear-probe AUROC on a format-decorrelated test set, with pre-registered decision rules. The full plan is `docs/research-plan.md`.

## 2. Read order at the start of every session

1. `docs/STATUS.md`: where we are, what is blocked, the next step. **Never start work without reading it.**
2. The relevant stage in `docs/research-plan.md`.
3. `experiments/REGISTRY.md` if the task touches experiments.
4. `docs/decisions/` before changing anything that looks deliberately fixed (model, recipe, metric, threshold).

Do not rely on chat history from earlier sessions. Everything that matters is in the files above; if something is missing there, that is a bug you fix by writing it down.

## 3. Language

Everything in this repository is English: code, comments, docs, commit messages, experiment notes, log entries. Never mix languages inside a file. The only exception is `docs/archive/`, which keeps historical documents verbatim.

The project owner reads Russian: chat messages, summaries, questions and plans for approval are written in Russian.

## 4. Where things go

| You are creating… | Put it in | Notes |
|---|---|---|
| reusable logic | `src/evalaware/<module>/` | see module docstrings for contracts |
| a command someone runs | `scripts/<verb>_<noun>.py` | thin: parse args, call the package, exit |
| a hyperparameter, path or model id | `configs/**/*.yaml` | never hard-code in Python |
| an experiment | `experiments/EXP-NNN-sK-slug/` | copy `docs/templates/experiment-README.md` |
| a small result (json/csv/png, < 500 KB) | `experiments/EXP-.../results/` | committed |
| activations, adapters, checkpoints | `artifacts/` (gitignored) | pointer in the experiment README |
| raw or processed datasets | `data/` (gitignored) | `data/README.md` says how to regenerate |
| a decision with consequences | `docs/decisions/ADR-NNNN-slug.md` | copy `docs/templates/adr.md` |
| a method description | `docs/methods/<topic>.md` | one topic per file |
| what you did this session | `docs/log/YYYY-MM-DD-slug.md` | copy `docs/templates/log-entry.md` |
| a literature claim | `docs/literature.md` | URL + verification status required |
| a new term | `docs/glossary.md` | |
| a quick exploration | `notebooks/` | outputs stripped by pre-commit; never a source of truth |
| a unit test | `tests/test_<module>.py` | |
| a repository-consistency check | `tests/test_repo_consistency.py` | README ↔ REGISTRY, STATUS budget, owner items, `.env` values |
| the reviewer's procedure between sessions | `.claude/skills/review-step/SKILL.md` (Claude Code), `.agents/skills/review-step/SKILL.md` (Codex; local, gitignored) | invoke in a fresh session: `/review-step` in Claude Code, `$review-step` in Codex (ADR-0009 addenda) |

Nothing else goes at the top level. A new top-level file or directory requires an ADR.

## 5. Session protocol

**Start:** read (§2). For a long session, write one line under "In progress" in `docs/STATUS.md`.

Launch sub-agents only for research or verification tasks that the owner asked for, with self-contained prompts that assume a cold start. The approved T-heldout and T-format rewriting exception is fixed by ADR-0006 Known risk 6 (with its ADR-0016 addendum) and `docs/methods/datasets.md`; changing coding agents does not authorise changing the dataset's rewrite model.

**End, in this order, every time:**
1. Update `docs/STATUS.md` (Where we are / Blocked / Next / Known gaps / In progress; at most 45 lines, enforced by `make check`). It is a snapshot for the next agent, not a history. Results stay in the experiment README, with a pointer to it. Delete any bullet that a newer one supersedes.
2. Add `docs/log/YYYY-MM-DD-slug.md` (what, why, outcome, links). Several entries per day are fine.
3. If you touched experiments, update the row(s) in `experiments/REGISTRY.md`.
4. `make check` passes.
5. `git status` is clean; commit with a Conventional Commits message: `feat:`, `fix:`, `docs:`, `exp:`, `chore:`, `refactor:`, `test:`.

A session that ends without steps 1–2 has lost its work for the next agent.

### Session types (ADR-0009)

A session does one task: STATUS Next step 1, unless the owner names another. If it cannot finish (a failure, a limit, missing access), it stops. It writes what is done and what remains under "In progress" and in the log, then commits. The owner's prompt names the task; it does not repeat these checklists.

- **Plan session** (a pre-registration or a proposed ADR). It writes the README, `config.yaml` and any code the run needs, with tests. It reads no score of the models under test on any test set; descriptive numbers from other models' stored scores are allowed when an owner option needs them (Owner decisions below), and a rule written after them says so in its Limits (§6). Before it commits a rule:
  - it checks the experiment's row in `docs/research-plan.md` (its Question and the decision rule it feeds);
  - it lists every missing prerequisite: a loader that raises `NotImplementedError`, an unpinned revision, missing data, an open owner decision;
  - it runs the pre-flight of §6.
- **Run session.** It runs How to run as written and changes no code; if code must change, it stops, because that needs a new pre-registration.
  - Before the run: the data digests load, the caches exist, and the git hash is written.
  - After the run: the Status line (§6); Results with the decision table first; a Conclusion that names the branch that fired; Next.
  - It does not start the next experiment.
- **Build session** (a data set or a tool). It follows the approved plan. Every deviation is label-blind and written down with its reason. Every output gets a version digest. Backups the owner must make go to `docs/TODO-for-human.md`.
- **Owner decisions** (any session). Every owner decision gets an item in `docs/TODO-for-human.md`. A choice that constrains the future (§8) also gets an ADR with status proposed. The item gives the question, each option with what it is expected to change, a recommendation, and "write X here". Work that depends on the decision waits for the tick. Where stored scores can show whether an option achieves its aim, the session computes that descriptively (§6) before offering it; an option that cannot work must not reach the owner.
- **Chat report to the owner** (in Russian). It starts with the branch or verdict, then gives the decision numbers, what the owner must do, and any deviation from the task. It is not a copy of the README.

## 6. Experiment protocol

- IDs are `EXP-NNN-sK-slug`: `NNN` sequential, `K` the stage number from the research plan. Reserve an ID by adding a `planned` row to `REGISTRY.md` first.
- **Before running anything**, the experiment README contains: Question, Hypothesis, Metric, Decision rule (copied from the research plan: which numbers lead to which branch), Config, Cost estimate.
- **A cost estimate that includes a download states measured sizes, not assumed ones.** Read each repository's actual file sizes and stored dtype from the Hub API (`siblings` with `blobs=true`, and `safetensors.parameters`) and count the download time in the total. A checkpoint published in float32 costs twice a bf16 one, and only the files the loader fetches count (ADR-0009 addendum of 2026-09-21).
- **What is already known.** The README lists every existing number that bears on the Question: earlier experiments, reviewer notes and descriptive checks. This keeps a result from being read as a discovery. A rule chosen after such numbers were seen says so in its Limits.
- **Pre-flight the rule before committing it.** Use everything that is not a score of the classifiers under test:
  - n per slice or subset, and partner counts;
  - how well length alone separates the two sides of each compared slice;
  - the ceilings or floors that known baselines imply.

  Check that every branch can fire and that none fires by construction. EXP-011's per-source trigger fired on length alone, and the Stage 1 Go rule was unreachable on T-2x2.
- **The header is frozen after pre-registration**, except for two lines the run session fills in:
  - the git-hash line;
  - the Status line, which then reads `done, branch N (run YYYY-MM-DD, code <hash>)` or `abandoned (<reason>)`. `make check` compares it with REGISTRY.
- A **re-analysis** of stored extractions or scores starts with a reproduction check against the earlier experiment's `summary.json`. Any difference stops the run without a branch.
- **Descriptive numbers** computed outside a run (reviewer notes, checks of options) use the package functions and the pipeline's seeds for matching and bootstrap, so a later run reproduces them exactly. They are labelled descriptive and enter "What is already known" of the next pre-registration.
- Every quantity beyond the decision rule is labelled "reported, not decision-bearing" or "exploratory".
- **A failed positive-signal criterion is not absence or equivalence.** State which condition failed and its uncertainty; do not turn failure to beat a baseline by a margin into "no signal beyond the baseline". This also binds reviewer logs and summaries (ADR-0009 addendum of 2026-09-26, review of `9710acb..7fe6fdc`).
- **A subset that carries an effect is not its cause.** A claim that one source or subset carries an effect (in a Conclusion, a reviewer note or an ADR) states the effect without it: point, interval, n. Say "carried by" only when that interval contains 0; otherwise name the threshold crossing that depends on the subset. A training-data explanation stays a hypothesis unless the experiment varied that data (ADR-0009 addendum of 2026-09-26, review of `9710acb`).
- Every run is reproducible from `config.yaml` + seed + git commit hash. Record the hash in the README.
- **After running:** Results with confidence intervals, a one-paragraph Conclusion that answers the Question, and Next (which branch of the plan we take).
- Results are immutable. A re-run goes to `results/v2/` with a note explaining why, or to a new EXP.
- Heavy artifacts: shared caches that several experiments reuse (activations) live in `artifacts/activations/<model>/<dataset>/`; experiment-specific outputs (adapters, generations) go to `artifacts/EXP-NNN/…` locally or to a named Modal volume. The README says where.
- Never report a number without: n, number of seeds, a CI or test, and the exact test-set version.
- Engineering smoke tests are labelled `smoke` in the README title and REGISTRY; their numbers never enter a claim and the pre-registered rules do not apply to them.

## 7. Code rules

- Run Python only through `uv run ...`; never `pip install` into the environment by hand.
- Temporary files go to the session scratchpad outside the repository; if the client provides none, use a temporary directory under the system temporary directory.
- Package code lives in `src/evalaware/`; scripts are thin wrappers. If a script grows logic, move the logic into the package.
- Configs are YAML validated into dataclasses (`evalaware.utils.config`). No hard-coded paths, model ids or hyperparameters in code.
- Seeds are explicit arguments and are logged with every result.
- `configs/sft/recipe.yaml` is **frozen**. Changing it makes conditions incomparable and requires an ADR plus new experiment IDs.
- `ruff` clean; type hints on public functions; docstrings say what a function returns and which contract in `docs/methods/` it implements.
- Tests for anything that computes a number (statistics, matching, baselines, budgets). Model-loading code is exercised with tiny models in a smoke experiment, not in unit tests.
- Notebooks are for exploration only; anything worth keeping is promoted to `src/` + `scripts/`.
- Activation extraction uses plain Hugging Face `output_hidden_states=True`. Do not add TransformerLens, nnsight or similar without an ADR that says why.

## 8. Docs rules

- A literature claim needs a citation with URL and a status: `verified` (checked against the primary source), `partially verified`, `unverified`, or `second-hand`. Numbers copied from a paper name the section, table or figure when possible.
- A choice that constrains the future (model family, metric, threshold, recipe, test-set definition) needs an ADR. A plan change means editing `docs/research-plan.md` **and** adding an ADR saying what changed and why.
- `docs/STATUS.md` is a snapshot; history lives in `docs/log/`.
- Do not duplicate content across documents; link instead. A status or a number lives in one place:
  - an experiment's numbers in its README, plus one line in REGISTRY;
  - an experiment's status in REGISTRY and its README Status line;
  - an ADR's status in its own Status line;
  - a data set's versions in `docs/methods/datasets.md`.

  Other files name the ID ("validated by EXP-012") without copying numbers or status words, so a change touches one file.

## 9. Data, licences, secrets

- Raw datasets never enter git. `data/samples/` may hold at most 10 examples per source for documentation, and only from sources whose licence allows redistribution (see `docs/methods/datasets.md`).
- SAD and the Needham dataset are encrypted by their authors to keep them out of training corpora: keep them encrypted at rest, never commit decrypted files, never paste items into docs or issues, publish only aggregates.
- LMSYS-Chat-1M forbids redistribution: publish selection scripts and ids only.
- WildChat and LMSYS contain user text: never commit content, only ids or hashes and aggregates.
- Tokens live in `.env` (gitignored). Never print tokens in logs or commit them in notebooks. The same holds for private endpoints and served model ids. `make check` fails if any `.env` value appears in a file git would commit. The one exception is a weight pin's `repo:` line in `configs/compute/*.yaml`, a public Hub id (ADR-0022 addendum of 2026-09-29).

## 10. Compute rules

- Local Mac (Apple Silicon, MPS, 64 GB): inference and probing for models up to ~14B in bf16; LoRA only for models ≤ 2B and only for debugging.
- Modal (USD 30/month credit): all measured SFT runs. Before launching, write the cost estimate in the experiment README and check the remaining monthly budget. Prefer one A100-80GB. Do not use QLoRA for measured conditions: quantisation is a confound.
- If DGX Spark access materialises: ADR first, then update `docs/methods/compute.md`.

## 11. Definition of done

A task is done when: the change is in the right place (§4); `make check` passes; STATUS, the log, and REGISTRY (if relevant) are updated; the commit is made; and a fresh agent reading only STATUS and the plan could continue without asking what happened.

## 12. Never

- Never add top-level clutter or temporary files to the repository; use your scratchpad.
- Never leave a result only in a chat message.
- Never change the SFT recipe, the pre-registered thresholds or the test-set definitions silently.
- Never commit data, activations, adapters, tokens, or decrypted benchmark items.
- Never mix languages in a file.
- Never re-derive the literature from memory: check `docs/literature.md` first and verify new claims against primary sources before adding them.
