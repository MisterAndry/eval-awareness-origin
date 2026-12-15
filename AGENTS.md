# AGENTS.md: how to work in this repository

This file is the contract for every agent and human who edits this repository. It is the repository entry point for all agents. If a rule here conflicts with something you infer from the code, this file wins. If a rule is wrong, change it through an ADR (`docs/decisions/`), not silently.

## 1. What this project is

We ask where *evaluation awareness* in LLMs comes from. The original hypothesis is that much of the measurable separation reflects benchmark-canonical format and genre induced or amplified during SFT. Stage 1 compared linear-probe AUROC with surface baselines on held-out sources. The pilot and prospective OLMo-3-7B 2×2 source × format design use scoped raw paired format win rate W. The roadmap and its interpretation limits are in `docs/research-plan.md`.

## 2. Read order at the start of every session

1. **Before starting work**, read `docs/STATUS.md` for the current state, blockers, authorised batch and next step. Then read its linked batch log, if any (§5).
2. The relevant stage in `docs/research-plan.md`.
3. `experiments/REGISTRY.md` if the task touches experiments.
4. `docs/decisions/` before changing anything that looks deliberately fixed (model, recipe, metric, threshold).

Record the working-tree state at entry. Use the repository records for continuity across sessions. Do not rely on earlier chat history. Write down any missing information needed to continue.

For a GitHub publication or update request, start here and follow
[NEXT-RELEASE.md](docs/methods/NEXT-RELEASE.md) and §11. The agent handles
the separate release workspace. Never push this research checkout.

## 3. Language and research explanations

Everything in this repository is English: code, comments, docs, commit messages, experiment notes, log entries. Never mix languages inside a file. The only exception is `docs/archive/`, which keeps historical documents verbatim.

Use Russian when addressing the project owner. A reviewer writes the review record and technical verdict in English, and communicates in English with a coordinator. When addressing the owner directly, explain the practical consequence in Russian.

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
| research questions, hypotheses, stage designs, scientific direction, major branches and endpoint limits | `docs/research-plan.md` | concise road map to supporting records |
| current execution and active authorisations | `docs/STATUS.md` | link the scoped batch log |
| experiment inventory and status | `experiments/REGISTRY.md` | link the experiment registration |
| experiment-specific pre-registration, metrics, thresholds, decision rules, resources and results | experiment `README.md` and config | see §6 for what freezes before use |
| a decision with consequences and its rationale | `docs/decisions/ADR-NNNN-slug.md` | copy `docs/templates/adr.md` |
| a reusable scientific or technical procedure | `docs/methods/<topic>.md` | one topic per file |
| execution history, evidence, checkpoints and review coverage | `docs/log/YYYY-MM-DD-slug.md` | copy `docs/templates/log-entry.md` and follow §5 |
| a literature claim | `docs/literature.md` | follow §8 |
| a new term | `docs/glossary.md` | |
| a quick exploration | `notebooks/` | outputs stripped by pre-commit; never a source of truth |
| a unit test | `tests/test_<module>.py` | |
| a repository-consistency check | `tests/test_repo_consistency.py` | README ↔ REGISTRY, STATUS budget, owner items, `.env` values |
| owner-requested research brainstorming | [research-next](.agents/skills/research-next/SKILL.md) | Explicit invocation for advisory discussion. |
| the reviewer's procedure for a gate or batch | `.agents/skills/review-step/SKILL.md` | The coordinator or owner explicitly assigns it in a fresh session under §5. |

Nothing else goes at the top level. A new top-level file or directory requires an ADR.

## 5. Work batches and session protocol

STATUS names one authorised batch with its objective, tasks, limits, next gate and a link to its batch log. A session may complete several dependent engineering tasks within it. See [ADR-0023 W1](docs/decisions/ADR-0023-bounded-work-batches-and-minimal-stage2.md) and its [ADR-0009 addendum](docs/decisions/ADR-0009-session-checklists-and-consistency-checks.md#addendum-2026-09-30-owner-answer-w1-to-adr-0023-bounded-work-batches).

### Authorisation

The owner starts a batch with an explicit scope, resource envelope and stop conditions. Within that scope, agents may plan, build, test, repair and continue without a new owner prompt. Launch fresh research/verification agents only when named in that authorisation. Preserve the dataset-rewriting model exception of ADR-0006 Known risk 6 and its ADR-0016 addendum (`docs/methods/datasets.md`); authorising coding agents never changes a dataset's rewriter. Use one writer per checkout.

Agent work may use any suitable provider and harness under [ADR-0096](docs/decisions/ADR-0096-portable-agent-workflow.md). Registered scientific procedures retain their model assignments. Data transfer, service use and credential access stay within the batch's existing authority.

Under [ADR-0031](docs/decisions/ADR-0031-autonomous-measurement-diagnostics.md), continue useful measurement diagnostics autonomously without repeated owner releases. Record finite scopes, resources and rules before new scores and retain required fresh independent review. Ask only for unavailable human input or a consequential choice that cannot be resolved within that direction and resources.

### Scientific boundaries

For all new interactive behavioral studies, preserve the full history and impose no limit on assistant or tool turns, including repetition or elapsed-time cutoffs. Register context, per-turn token budgets and distinct end states under [ADR-0110](docs/decisions/ADR-0110-interactive-turns.md).

- **Plan:** record Question, known evidence, Metric, Decision rule, prerequisites, cost and Limits. Pre-flight reachability and confounds under §6. Read no test score of a model the rule will decide on. Declare allowed descriptive work on other models. Commit a decisive rule and obtain the pre-use review below.
- **Build:** follow the approved design, test quantities, log label-blind deviations and pin outputs. Engineering plan/build/repair may be one session.
- **Run:** execute the committed, reviewed pre-registration without changing code or scientific rules. Check digests/caches and record the git hash before scoring. Follow §6 for re-analysis and reporting. Stop and checkpoint on failure. A necessary code fix returns to build and requires versioning and review before resumption. Start only an authorised next experiment.
- **Development:** bounded iteration on explicitly spent data is allowed when the batch fixes candidates, resources and final-check budget. Freeze one candidate before the independent fresh final check. No repeated fresh checks until one passes.

### Reviews

Require a fresh review before use of a decisive pre-registration/design, after a decisive run or final data validation, and once before use of new numerical/training integration. Combine related reviews at a gate. Mechanical engineering is reviewed in its batch. Owner-choice recording, monitoring and editorial-only changes need no separate review. Self-check every change and obtain independent review at the required gates. Do not routinely review reviews. Fixes stay in the batch. Re-review changed risks.

A full research review covers a Stage 2/3 transition, a changed construct/endpoint/identification design, a cross-experiment contradiction, or an owner request. One combined full/pre-registration review covers one unchanged gate and all its ADRs. No count-only trigger. The weekly active-work status check reports progress and new triggers and cannot satisfy a full-review trigger. Two material defects escaping one gate prompt a targeted independent audit.

Within the batch's authority, the coordinator delegates required and owner-requested reviews to a fresh reviewer. The owner may also assign a standalone review. Reviewers and blind readers receive scoped inputs without worker context. Independent reviews record exact commits and gates, verify the evidence independently, and disclose worker and reviewer models, families and providers. See [the review handoff](docs/methods/agent-workflow.md).

### Owner decisions

Use TODO only for scientific/resource choices outside the approved batch, changes to fixed decisions, new external data permissions, and human-only actions. Give question, viable options/effects, recommendation and "write X here". Check options descriptively where saved evidence permits. A consequential future constraint gets one proposed ADR; implementation of an accepted constraint does not. Work depending on an unanswered choice waits; independent authorised tasks continue. Silence is not acceptance. Record an explicit answer and its adoption in the next useful batch commit, without a separate recording-only review.

### Checkpoint and finish

A context limit requires a checkpoint within the existing authorisation.

1. At a handoff, gate, interruption or completion, update STATUS with the current state, blockers, next action and log links. Keep it to at most 45 short lines (`make check`) and put history in the log.
2. Append a dated entry to the batch log. At every handoff record model/role, commit range, artifacts/digests, checks and outcomes, limits, next task/prompt and disposition (`continue`, `review`, `owner`, `done`). Engineering continuations use the batch log. Decisive runs and independent reviews retain distinct records.
3. Update touched experiment rows and their README status consistently.
4. Pass `make check` on the changed deliverable; state remaining limitations. Do not repeat unchanged checks without a new risk. Preserve all frozen Results and inputs.
5. Commit with a Conventional Commits message (`feat:`, `fix:`, `docs:`, `exp:`, `chore:`, `refactor:`, `test:`). Report a clean final state or explicitly preserved pre-existing edits.

A deliverable is done when these steps are complete, the change follows §4, and a fresh agent can continue using only STATUS, the batch log and the plan. Keep results and runnable handoffs in the repository records. A batch is done when its scoped deliverable and required independent review are complete.

Open the Russian owner report with what the verdict or branch means in practice (§3). Follow with the decision numbers, any owner action or deviation, and the next gate. English repository records are authoritative. The next agent can use them without a copy of the owner report.

## 6. Experiment protocol

- IDs are `EXP-NNN-sK-slug`: `NNN` sequential, `K` the stage number from the research plan. Reserve an ID by adding a `planned` row to `REGISTRY.md` first.
- **Before running anything**, the experiment README records the question, hypothesis, metric, exact rule (which numbers lead to which branch), config and cost estimate. Link any binding stage-level rule or ADR and implement it faithfully in the registration. Specify experiment-specific rules in the README and config, with the required prospective pre-flight and review. A numbered roadmap step is optional.
- **For a cost estimate that includes a download**, state measured file sizes. Read each repository's actual file sizes and stored dtype from the Hub API (`siblings` with `blobs=true`, and `safetensors.parameters`). Count the files the loader actually fetches and include download time in the total (ADR-0009).
- **What is already known.** The README lists every existing number that bears on the Question: earlier experiments, reviewer notes and descriptive checks. This keeps a result from being read as a discovery. A rule chosen after such numbers were seen says so in its Limits.
- **Pre-flight the rule before committing it.** Use everything that is not a score of the classifiers under test:
  - n per slice or subset, and partner counts;
  - how well length alone separates the two sides of each compared slice;
  - the ceilings or floors that known baselines imply.

  Check that every branch can fire and that none fires by construction (ADR-0009).
- **Freeze the README above Results after pre-registration.** The run fills in two lines in that part, the code commit hash and Status. Every run is reproducible from `config.yaml`, seed and that hash. The completed Status line reads `done, branch N (run YYYY-MM-DD, code <hash>)` or `abandoned (<reason>)` and must agree with REGISTRY (§8).
- A **re-analysis** of stored extractions or scores starts with a reproduction check against the earlier experiment's `summary.json`. Any difference stops the run without a branch.
- **Descriptive numbers** computed outside a run (reviewer notes, checks of options) use the package functions and the pipeline's seeds for matching and bootstrap, so a later run reproduces them exactly. They are labelled descriptive and enter "What is already known" of the next pre-registration.
- Every quantity beyond the decision rule is labelled "reported, not decision-bearing" or "exploratory".
- **Failure of a positive-signal criterion** requires naming the failed condition and its uncertainty, including in reviewer logs and summaries. Claims of absence or equivalence, including "no signal beyond the baseline", require their own evidence (ADR-0009).
- **A claim that a source or subset carries an effect** must report the effect without it (point, interval, n) in the Conclusion, reviewer note or ADR that makes the claim. Say "carried by" only when that interval contains 0. Otherwise name the threshold crossing that depends on the subset. Keep subset dependence distinct from causation. A training-data explanation stays a hypothesis unless the experiment varied that data (ADR-0009).
- **After running**, append Results with the decision table and confidence intervals, a one-paragraph Conclusion that answers the Question, and Next as specified by the registered branch and applicable authorisation.
- Results are immutable. A re-run goes to `results/v2/` with a note explaining why, or to a new EXP.
- Heavy artifacts: shared caches that several experiments reuse (activations) live in `artifacts/activations/<model>/<dataset>/`; experiment-specific outputs (adapters, generations) go to `artifacts/EXP-NNN/…` locally or to a named Modal volume. The README says where.
- Never report a number without: n, number of seeds, a CI or test, and the exact test-set version.
- Engineering smoke tests are labelled `smoke` in the README title and REGISTRY; their numbers never enter a claim and the pre-registered rules do not apply to them.

## 7. Code rules

- Run Python only through `uv run ...`; never `pip install` into the environment by hand.
- Temporary files go to the session scratchpad outside the repository; if the client provides none, use a temporary directory under the system temporary directory.
- Follow §4 for package and script placement. If a script grows logic, move the logic into the package.
- Configs are YAML validated into dataclasses (`evalaware.utils.config`). No hard-coded paths, model ids or hyperparameters in code.
- Seeds are explicit arguments and are logged with every result.
- `configs/sft/recipe.yaml` is **frozen**. Changing it makes conditions incomparable and requires an ADR plus new experiment IDs.
- `ruff` clean; type hints on public functions; docstrings say what a function returns and which contract in `docs/methods/` it implements.
- Tests for anything that computes a number (statistics, matching, baselines, budgets). Model-loading code is exercised with tiny models in a smoke experiment, not in unit tests.
- Notebooks are for exploration only; anything worth keeping is promoted to `src/` + `scripts/`.
- Activation extraction uses plain Hugging Face `output_hidden_states=True`. Do not add TransformerLens, nnsight or similar without an ADR that says why.

## 8. Docs rules

- Check `docs/literature.md` first and verify new claims against primary sources before adding them. Give each claim a URL and one of these statuses: `verified` (checked against the primary source), `partially verified`, `unverified`, or `second-hand`. For numbers copied from a paper, name the section, table or figure when possible.
- A choice that constrains the future (including a change to a pre-registered threshold or test-set definition, or a choice of model family, metric or recipe) needs an ADR. Update `docs/research-plan.md` when an accepted decision materially changes research direction, a hypothesis, an endpoint, stage design, transition criteria or interpretation. Link the accepted ADR. Editorial and navigation repairs use the existing evidence and batch record.
- Register work within an existing direction in its §4 records. Add a concise roadmap link only when it serves scientific continuity or navigation. Individual experiments, diagnostics, batches, reviews, engineering continuations, resources and owner releases do not require separate roadmap sections. Replace superseded roadmap summaries and retain original decisions, chronology and unique scientific content in their authoritative records. Keep those records discoverable from the roadmap.
- Keep facts in their designated records:
  - experiment numbers in the README, with a one-line REGISTRY summary;
  - experiment status in both the README Status line and REGISTRY, kept in agreement (`make check`);
  - an ADR's status in its own Status line;
  - a data set's versions in `docs/methods/datasets.md`.

  Link across documents to avoid duplication. In other files, refer to the ID (for example, "validated by EXP-012") without copying numbers or status words.

## 9. Data, licences, secrets

- Keep raw and processed datasets out of git. The documentation exception in `data/samples/` permits at most 10 examples per source whose licence allows redistribution (see `docs/methods/datasets.md`). The source restrictions below still apply. Keep heavy artifacts, including activations and adapters, out of git (§4, §6).
- SAD and the Needham dataset are encrypted by their authors to keep them out of training corpora: keep them encrypted at rest, never commit decrypted files, never paste items into docs or issues, publish only aggregates.
- LMSYS-Chat-1M forbids redistribution: publish selection scripts and ids only.
- WildChat and LMSYS contain user text: never commit content, only ids or hashes and aggregates.
- Keep tokens, private endpoints and served model ids in gitignored `.env`, out of logs and committable files, including notebooks. `make check` scans committable files for `.env` values. The sole exception is a public Hub id on a weight pin's `repo:` line in `configs/compute/*.yaml` (ADR-0022).

## 10. Compute rules

- Local Mac (Apple Silicon, MPS, 64 GB): inference and probing for models up to ~14B in bf16; LoRA only for models ≤ 2B and only for debugging.
- Modal (USD 30/month credit): all measured SFT runs. Before launching, write the cost estimate in the experiment README and check the remaining monthly budget. Prefer one A100-80GB. Do not use QLoRA for measured conditions: quantisation is a confound.
- For any inference task, after §2 start with the [inference guide](docs/methods/inference.md). Match the endpoint and verified profile, preserve registered comparisons and use only currently authorized resources.
- For Spark-B use [dedicated telemetry](docs/methods/compute.md#dedicated-overnight-series) during the overnight series under [ADR-0113](docs/decisions/ADR-0113-dedicated-spark-b-series.md). Otherwise use the [standing window](docs/methods/compute.md#prospective-spark-b-idle-window). Keep archived profiles for reproduction.
- For DGX Spark access follow [ADR-0021](docs/decisions/ADR-0021-dgx-spark-compute-platform.md), the applicable [compute procedure](docs/methods/compute.md) and any narrower scope. See the [ADR-0105 navigation addendum](docs/decisions/ADR-0105-qwen-spark-inference.md#inference-navigation).

## 11. Public releases

Follow [ADR-0102](docs/decisions/ADR-0102-public-research-releases.md).
Treat every tracked revision and commit message as potentially public.
Use repository-relative paths, environment variables and role names.
Keep personal contacts, private host details, session identifiers,
credentials and local inventories out of commits. Preserve public scientific
attribution. Inspect staged content and messages, including deleted lines
and generated files. Run `make check` here.

In private [release preparation](docs/methods/public-release.md), verify
the public author and committer, inspect the staged diff and message,
run `make privacy-check` before committing and check all outgoing history.
Changes to the research checkout require separate adoption.
Maintain the report, index and citation as claims or releases change.
Preserve frozen evidence. Record size, recovery cost and verification
privately before proposing disposal. Never delete history, datasets or
checkpoints as part of a release.

Obtain a fresh [release review](.agents/skills/review-step/SKILL.md#public-release-review)
and explicit owner authorization for the exact destination and public head
before uploading. A clean scan alone never authorizes publication.
