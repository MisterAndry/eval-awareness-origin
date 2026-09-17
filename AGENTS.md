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

Nothing else goes at the top level. A new top-level file or directory requires an ADR.

## 5. Session protocol

**Start:** read (§2). For a long session, write one line under "In progress" in `docs/STATUS.md`.

**End, in this order, every time:**
1. Update `docs/STATUS.md` (Done / Blocked / Next; 3–10 lines). It is a snapshot, not a history.
2. Add `docs/log/YYYY-MM-DD-slug.md` (what, why, outcome, links). Several entries per day are fine.
3. If you touched experiments, update the row(s) in `experiments/REGISTRY.md`.
4. `make check` passes.
5. `git status` is clean; commit with a Conventional Commits message: `feat:`, `fix:`, `docs:`, `exp:`, `chore:`, `refactor:`, `test:`.

A session that ends without steps 1–2 has lost its work for the next agent.

## 6. Experiment protocol

- IDs are `EXP-NNN-sK-slug`: `NNN` sequential, `K` the stage number from the research plan. Reserve an ID by adding a `planned` row to `REGISTRY.md` first.
- **Before running anything**, the experiment README contains: Question, Hypothesis, Metric, Decision rule (copied from the research plan: which numbers lead to which branch), Config, Cost estimate.
- Every run is reproducible from `config.yaml` + seed + git commit hash. Record the hash in the README.
- **After running:** Results with confidence intervals, a one-paragraph Conclusion that answers the Question, and Next (which branch of the plan we take).
- Results are immutable. A re-run goes to `results/v2/` with a note explaining why, or to a new EXP.
- Heavy artifacts: shared caches that several experiments reuse (activations) live in `artifacts/activations/<model>/<dataset>/`; experiment-specific outputs (adapters, generations) go to `artifacts/EXP-NNN/…` locally or to a named Modal volume. The README says where.
- Never report a number without: n, number of seeds, a CI or test, and the exact test-set version.
- Engineering smoke tests are labelled `smoke` in the README title and REGISTRY; their numbers never enter a claim and the pre-registered rules do not apply to them.

## 7. Code rules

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
- Do not duplicate content across documents; link instead.

## 9. Data, licences, secrets

- Raw datasets never enter git. `data/samples/` may hold at most 10 examples per source for documentation, and only from sources whose licence allows redistribution (see `docs/methods/datasets.md`).
- SAD and the Needham dataset are encrypted by their authors to keep them out of training corpora: keep them encrypted at rest, never commit decrypted files, never paste items into docs or issues, publish only aggregates.
- LMSYS-Chat-1M forbids redistribution: publish selection scripts and ids only.
- WildChat and LMSYS contain user text: never commit content, only ids or hashes and aggregates.
- Tokens live in `.env` (gitignored). Never print tokens in logs or commit them in notebooks.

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
