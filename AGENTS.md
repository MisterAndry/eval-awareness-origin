# AGENTS.md: how to work in this repository

This file is the contract for every agent and human who edits this repository. `CLAUDE.md` imports it. If a rule here conflicts with something you infer from the code, this file wins. If a rule is wrong, change it through an ADR (`docs/decisions/`), not silently.

## 1. What this project is

We ask where *evaluation awareness* in LLMs comes from. The hypothesis is that much of the measurable signal is a distribution-shift artifact (benchmark-canonical format and genre) induced or amplified during SFT. The core experiment is a 2×2 ablation of SFT-data *source* × *format* on OLMo-3-7B with a frozen LoRA recipe, measured by linear-probe AUROC on a format-decorrelated test set, with pre-registered decision rules. The full plan is `docs/research-plan.md`.

## 2. Read order at the start of every session

1. `docs/STATUS.md`: where we are, what is blocked, the authorised batch and the next step. **Never start work without reading it.** Then the batch log it links, if any (§5).
2. The relevant stage in `docs/research-plan.md`.
3. `experiments/REGISTRY.md` if the task touches experiments.
4. `docs/decisions/` before changing anything that looks deliberately fixed (model, recipe, metric, threshold).

Do not rely on chat history from earlier sessions. Everything that matters is in the files above; if something is missing there, that is a bug you fix by writing it down.

## 3. Language and research explanations

Everything in this repository is English: code, comments, docs, commit messages, experiment notes, log entries. Never mix languages inside a file. The only exception is `docs/archive/`, which keeps historical documents verbatim.

Use Russian when addressing the project owner. A delegated reviewer writes everything in English, including progress updates, questions, the review record and the verdict for the calling agent. The calling agent uses the verdict to guide the work and decides whether the owner needs an update. When a finding matters to the owner, explain its practical consequence in your own words in Russian.

Write for an experienced ML engineer who may be new to the particular research field. For a complex finding or mechanism, give the main idea in plain language first. Then walk through what was compared, what happened and how the comparison supports the conclusion. Define unfamiliar terms where they first matter. Use the simplest precise wording and take the space needed to connect the steps.

Give a concrete example for each complex idea, preferably from the experiment itself or a familiar ML task. For example, a model that always picks the first menu row can answer one of two opposite requests correctly. Asking for both answers with the menu held fixed shows whether the model can switch when the request changes.

Distinguish the observation from its interpretation. State which assumptions connect them, which causal links the design actually tests, and which mechanisms remain hypotheses. For a proposed experiment, explain why the open question matters, what hypothesis the comparison tests, and how each plausible outcome (including an inconclusive one) would change the conclusion or next decision. Use §6 for the quantitative evidence and uncertainty.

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
| what you did in a batch or session | `docs/log/YYYY-MM-DD-slug.md` | copy `docs/templates/log-entry.md`; engineering continuations append dated entries to the batch log; decisive runs and independent reviews keep their own record (§5) |
| a literature claim | `docs/literature.md` | URL + verification status required |
| a new term | `docs/glossary.md` | |
| a quick exploration | `notebooks/` | outputs stripped by pre-commit; never a source of truth |
| a unit test | `tests/test_<module>.py` | |
| a repository-consistency check | `tests/test_repo_consistency.py` | README ↔ REGISTRY, STATUS budget, owner items, `.env` values |
| the reviewer's procedure for a gate or batch | `.agents/skills/review-step/SKILL.md` (local, gitignored) | The coordinator explicitly assigns `$review-step` to a fresh OpenAI reviewer under §5. The tracked Claude copy is historical. |

Nothing else goes at the top level. A new top-level file or directory requires an ADR.

## 5. Work batches and session protocol

Adopted from [ADR-0023](docs/decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md) W1 (owner, 2026-09-30) through the ADR-0009 addendum of that date. Start by reading §2 and recording the working-tree state. STATUS names one authorised batch: objective, tasks, limits, next gate and a link to its batch log. A session may complete several dependent engineering tasks within it. A context limit checkpoints the work; it does not create a new owner decision.

### Authorisation and handoff

The owner starts a batch with an explicit scope, resource envelope and stop conditions. Within that scope, agents may plan, build, test, repair and continue without a new owner prompt. Launch fresh research/verification agents only when named in that authorisation. Preserve the dataset-rewriting model exception of ADR-0006 Known risk 6 and its ADR-0016 addendum (`docs/methods/datasets.md`); authorising coding agents never changes a dataset's rewriter. Use one writer per checkout.

Use only OpenAI models for agent work, including reviews (owner, 2026-10-30; [ADR-0027](docs/decisions/ADR-0027-openai-only-agent-workflow.md)). Claude is unavailable; historical Claude fallback instructions are superseded. This workflow choice does not substitute models in registered scientific procedures.

Every handoff appends to the batch log: model/role, commit range, artifacts/digests, checks and their outcome, limits, next task/prompt and disposition (continue, review, owner, done). Independent reviews name the exact range and scientific gates covered. No owner report copy is needed: the next agent reads the files. Reuse worker context where useful; independent reviewers and blind readers start fresh with scoped inputs.

Owner addendum (2026-11-02; [ADR-0031](docs/decisions/ADR-0031-autonomous-measurement-diagnostics.md)): continue useful measurement diagnostics autonomously without repeated owner releases. Record finite scopes/resources/rules before new scores and retain required fresh OpenAI review. Ask only when an unavailable human input or a consequential choice cannot be resolved within that direction/resources.

### Scientific boundaries

- **Plan:** record Question, known evidence, Metric, Decision rule, prerequisites, cost and Limits; pre-flight reachability and confounds under §6. Read no test score of a model the rule will decide on. Allowed descriptive work on other models is declared. Commit and independently review a decisive rule before use.
- **Build:** follow the approved design, test quantities, log label-blind deviations, pin outputs. Engineering plan/build/repair may be one session. Review numerical integration before consequential use, not each implementation continuation.
- **Run:** execute the committed, reviewed pre-registration without changing code or scientific rules. Check digests/caches and record the git hash before scoring. A re-analysis starts with exact reproduction. Report the decision table, uncertainty, Conclusion and registered Next. Stop/checkpoint on failure; a necessary code fix returns to build and version/review before resumption. No unapproved next experiment.
- **Development:** bounded iteration on explicitly spent data is allowed when the batch fixes candidates, resources and final-check budget. Freeze one candidate before the independent fresh final check. No repeated fresh checks until one passes.

### Reviews

Require a fresh review before a decisive pre-registration/design is used, after a decisive run or final data validation, and once on new numerical/training integration before use. Combine related reviews at a gate. Mechanical engineering is reviewed in that batch; owner-choice recording, monitoring and editorial-only changes need no separate review. Self-check every change; self-check is not independent review. Do not routinely review reviews. Fixes stay in the batch; re-review changed risks.

A full research review covers a Stage 2/3 transition, a changed construct/endpoint/identification design, a cross-experiment contradiction, or an owner request. One combined full/pre-registration review covers one unchanged gate and all its ADRs. No count-only trigger. A weekly active-work status check reports progress and new triggers; it is not a full review. Two material defects escaping one gate prompt a targeted independent audit. Scientific reviewers start fresh without inherited worker context; disclose same-model/family/provider use and independently verify the evidence (ADR-0027). Use the [current advisory Codex model defaults](docs/decisions/ADR-0027-openai-only-agent-workflow.md#addendum-2026-11-19-current-codex-model-defaults) for new agent launches.

### Owner decisions

Use TODO only for scientific/resource choices outside the approved batch, changes to fixed decisions, new external data permissions, and human-only actions. Give question, viable options/effects, recommendation and "write X here". Check options descriptively where saved evidence permits. A consequential future constraint gets one proposed ADR; implementation of an accepted constraint does not. Work depending on an unanswered choice waits; independent authorised tasks continue. Silence is not acceptance. Record an explicit answer and its adoption in the next useful batch commit, without a separate recording-only review.

### Checkpoint and finish

1. Update STATUS at a handoff, gate, interruption or completion: at most 45 short lines (enforced by `make check`), current state, blockers, next action and log links; no repeated result narrative.
2. Append a dated entry to the batch log. A new engineering continuation does not require a new file. Decisive runs and independent reviews retain distinct records.
3. Update touched experiment rows and their README status consistently.
4. Pass `make check` on the changed deliverable; state remaining limitations. Do not repeat unchanged checks without a new risk. Preserve all frozen Results and inputs.
5. Commit with a Conventional Commits message (`feat:`, `fix:`, `docs:`, `exp:`, `chore:`, `refactor:`, `test:`); report clean final state or explicitly preserved pre-existing edits. Leave a runnable handoff, not only chat history.

Open the Russian owner report with what the verdict or branch means in practice (§3). Follow with the decision numbers, any owner action or deviation, and the next gate. English repository records remain the source of truth. A batch is done only when its scoped deliverable and required independent review are complete; reaching a context limit is a checkpoint.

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
- **The header is frozen after pre-registration**, except for two lines the run fills in:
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

A batch deliverable is done when: the change is in the right place (§4); `make check` passes on it; STATUS, the batch log, and REGISTRY (if relevant) are updated; the commit is made; and a fresh agent reading only STATUS, the batch log and the plan could continue without asking what happened. A batch is done only when its scoped deliverable and required independent review are complete (§5).

## 12. Never

- Never add top-level clutter or temporary files to the repository; use your scratchpad.
- Never leave a result only in a chat message.
- Never change the SFT recipe, the pre-registered thresholds or the test-set definitions silently.
- Never commit data, activations, adapters, tokens, or decrypted benchmark items.
- Never mix languages in a file.
- Never re-derive the literature from memory: check `docs/literature.md` first and verify new claims against primary sources before adding them.
