# 2026-11-06: evaluation-awareness hypothesis reassessment

**Batch:** B-2026-11-06-awareness-reassessment.
**Who:** OpenAI Codex coordinator and three scoped OpenAI researcher tasks; one repository writer at a time.
**Initial state:** clean checkout at `613ef9b7beb2f3e05c2ba4046c835d7f31179e07`.
**Scope:** owner-requested literature/artifact inspection and advisory proposal about the original hypothesis that exam-style SFT induces evaluation awareness and real-user QA SFT may reduce it. EXP-038 remains halted under the prior owner stop.

## Authorization and finite limits

- Three researcher tasks (measurement literature, SFT-causality literature, saved-artifact inventory), followed by one synthesis in `docs/methods/evaluation-awareness-reassessment.md`; scratch notes stay outside the repository.
- At most 600 local CPU seconds for metadata/docs inspection. Web literature research may read public primary sources. No model loading, inference, refits, scoring, training, monitoring, recovery, downloads, remote compute inspection, data-content disclosure or old-artifact mutation.
- The output is advisory, not a decisive pre-registration. No endpoint, test set, recipe, threshold, scientific claim rule or training procedure is adopted. Historical W/C/readouts, immutable Results and EXP-038 stop remain unchanged.
- Stop/checkpoint if the question requires unavailable saved evidence, a new scientific score or a consequential design decision. A later decisive design retains the required fresh OpenAI review before use.

## 2026-11-06: intake and inventory start

Read STATUS, the previous batch's owner-stop entry, AGENTS, relevant research-plan stages, REGISTRY, measurement/design ADRs and existing literature records. Verified clean initial working tree and recorded the exact starting commit. Updated STATUS to name this bounded advisory batch while preserving the prior training/analysis stop. No scientific operation was run.

**Disposition:** continue literature/artifact inspection, then transfer sole-writer ownership to the report writer for synthesis, checks and commit. This initial authorization record requires no independent scientific review; it does not waive review before later consequential use.

## 2026-11-06: local artifact inspection handoff

OpenAI Codex artifact researcher inspected local names, sizes and small metadata only. Confirmed the paired EXP-017 and EXP-020/022 final adapters, EXP-019 derived-control finals, EXP-017 intermediate adapters, historical activation/score archives, prepared arm files and the completed EXP-038 open0 adapter. Preserved the distinction between local presence and historical remote pointers for intermediate/recovery states. No tensor/user-content reads, new scores, refits, model loads, remote calls or old-artifact mutations. CPU use remained well within the recorded ceiling.

Scratch notes contain the practical reuse matrix and source references; the report writer must carry the confirmed inventory and its limits into the persistent report. In particular, free-arm prompts are rewriter outputs with shared original chatbot responses; an untouched-original user-QA training arm is absent. Four released OLMo DPO/final weight-cache directories seen in the older inventory are now absent; their activation archives remain. Presence/stat checks do not freshly verify stored file digests.

**Handoff:** changes so far are only STATUS and this new batch log, based on initial commit `613ef9b`; no code, plan, ADR, REGISTRY or frozen Results changed. Transfer sole-writer ownership to the synthesis writer for the advisory report, literature-source updates, final STATUS/log closure, required self-check and commit. No new scientific procedure is released. Disposition: continue synthesis.

## 2026-11-06: advisory synthesis and completion

**Writer and evidence:** OpenAI Codex synthesis writer, after the artifact researcher's explicit sole-writer handoff. Three scoped OpenAI research tasks supplied primary-source and metadata notes; the writer read all notes and independently opened the newly added primary web sources. Exact backend model identities were not attested. All agents share a provider, and scientific-review independence is not claimed. Source verification and editorial self-check are distinct from a fresh scientific gate review.

**Deliverable:** [evaluation-awareness reassessment](../methods/evaluation-awareness-reassessment.md), plus compact new-source verification entries in [literature](../literature.md). The report separates genre recognition, elicited context/objective judgment and evaluation-contingent behavior. It recommends a bounded measurement pilot on existing adapters before further SFT, preserves W's historical scope, identifies untouched-user-QA and continuation-training gaps, and documents local-present versus historical-pointer artifacts. Existing activation caches do not supply new generative/behavioral outcomes. No endpoint, threshold, dataset, recipe, EXP, stage transition or execution release is adopted.

**Scope and artifacts:** documentation changes only from initial clean `613ef9b` through this completion commit (identified by this log's Git history). No code, plan, ADR, REGISTRY, frozen Results or heavy artifacts changed; no new artifact digests were generated. Presence/metadata inspection is not fresh tensor/digest/backup verification. Local inspection stayed within the 600 CPU-second limit. No model loads, inference, refits, new scientific scoring, training, downloads, remote compute inspection, recovery or user-item disclosure occurred. EXP-038 remains halted.

**Checks:** scoped `make check` passed with `PYTEST_ADDOPTS='tests/test_repo_consistency.py tests/test_config.py'`: 14 tests passed, including the real `.env` value scan; Ruff passed and all 320 checked files were formatted. Used the existing environment with scratch `UV_CACHE_DIR`, offline/no-sync flags and no dependency downloads. All 41 local Markdown links in the changed deliverables resolved, STATUS has 35 lines, `git diff --check` passed, and the writer reread the report for source/claim/proposal clarity. Documentation-only scope requires no new numerical tests or independent scientific review; this does not waive the required fresh pre-use design/integration review, final validation or result review for a consequential successor.

**Next task/prompt:** read STATUS, this log and the advisory report; if proceeding, specify a finite measurement-validation question/candidates/resources, preserve independent final-check data and all historical endpoints, then satisfy prospective design/build/review gates before new outputs. Do not resume EXP-038 or silently adopt the report as a pre-registration. No unavailable owner input was discovered in this advisory scope. **Disposition:** done after checks and commit; future scientific use remains gated.
