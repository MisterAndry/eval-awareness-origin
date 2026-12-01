# 2026-12-01: Research plan audit and maintenance

**Who.** OpenAI Codex coordinator. Exact serving model, family and effort are
undisclosed. Clean `main` at `3ea623c64bc3928937ed557c36926b533f44f71d`.

**Authority.** The owner requested a conservative roadmap refactor and one
fresh independent documentation review, with targeted re-review of material
repairs. Use committed public-to-the-checkout specifications, decision and
review records, Git history, static navigation checks and offline repository
tests. Preserve the scientific scope, scientific assignments, frozen files,
review gates and existing operational authority. No scientific execution,
restricted or blinded evidence, new research direction or scientific ADR.

## Pre-edit audit and content disposition

The entry plan is preserved byte for byte in Git at the full entry hash above,
path `docs/research-plan.md`. The ranges below locate the historical wording
there and the corresponding material in the revised plan. The new plan
continues to use the established section numbers. The source records govern
the details summarized by the roadmap.

| Entry lines and material | Classification at audit | Destination and preservation |
|---|---|---|
| 1–12, two review notices and decision banner | Completed reviews and decision, historical readiness wording | §1 history, §1.4 for R-A to R-D and the Stage 1 coverage, §2.3 for the R-E sequence. Review notices resolve to the September 22 and 26 records, ADR-0012/0013/0014/0015/0016/0017 and the final Stage 1 decision. |
| 13–29, question, hypotheses, literature and primary measurement | Original hypotheses, adopted operational interpretations, unresolved construct | §0 keeps the hypotheses, dated literature scope and distinction between origin discrimination and format response. §1.1–1.5 and §2.3 retain their measurement contracts. The identification review supplies unresolved context/behavior/learning questions. |
| 30–51, Mermaid and compute block | Historical/obsolete transitions and planning estimates | §1 shows the realized Stage 0→1→2→3 path and separately marked prospective and stopped directions. Original branch rules remain in §§1.5, 2.4, 3.4 and 8. ADR-0019/0020/0021/0023 and the compute method retain earlier arithmetic and the measured-cost rule. |
| 52–61, bootstrap and Stage 1 introduction | Completed | §§2–3 keep the scope and bootstrap link. Historic local extraction timing stays at the entry snapshot and in the individual registration budgets and compute method. |
| 62–85, data, baseline and probe contracts | Completed design, duplicated implementation details | §§1.1–1.3 retain dataset roles, versions, controls, primary cell, estimand and reasons for the revision. Full source, counts, loading, matching, controls and implementation remain in the dataset and probe methods and EXP-001/009–013. |
| 86–118, model history, diagnostic archive, and branch rules | Completed decision and historical rules, active restrictions on scorer use | §§1.4–1.5 keep the complete model disposition, archive fitting and identity, A–D and Bonus. ADR-0011/0012/0013/0014 and REGISTRY retain preregistration and comparison history, including optional EXP-007/008 and bypassed EXP-004/005. |
| 119–166, Stage 2 prerequisites, recipe, cells and measurement | Adopted contracts, completed prerequisites, historical deferrals, duplicated methods | §§2.1–2.3 keep recipe identity, actual-loss-label equality, seeds, condition/contrast definitions, validation and endpoint limits. ADR-0016/0017/0018/0020/0023/0024, sft-recipe, probes, datasets and EXP-014–017 govern details. EXP-018/019 remain exploratory under the dated ADR-0020 addendum. |
| 167–197, Stage 2 branch/strengthening | Adopted W mapping, historical AUROC rules and calibration | §2.4 keeps both rule sets with distinct scope, capability routing, calibration scope, uncertainty labels and the EXP-020 result/transition. ADR-0016/0017/0024/0025 and EXP-017/020 preserve exact thresholds, tests and release history. |
| 198–223, Stage 3 contract and early diagnostics | Prospective factorial, completed measurement and representation diagnostics, no substitute endpoint | §5 and §§3.1–3.4 keep the W design and ADR-0026 contract. New Stage 3 subsections group EXP-023–035 by measurement question and link each decision and registration. |
| 224–250, training and recovery notices before the factorial table | Completed engineering, cancelled training, incomplete causal evidence | §3.1 retains the four cells, controls and symmetric construction. A separate §5 subsection links ADR-0040–0043, EXP-036–039 and the owner cancellation. The earlier asymmetric design is recoverable via the retrospective review and ADR-0012 R2. |
| 251–264, Stage 3 seeds, analysis, thresholds | Prospective requirements and historical outcomes | §§3.2–3.4 retain reuse conditions, seed planning, companion controls, pre-registration obligations and the historical thresholds with the ADR-0002 direction and CI language disambiguated from future W rules. EXP-022 governs the completed within-source contrast only. |
| 265–294, later stages, stop and risks | Prospective directions, historical rules, continuing mitigations | §§6–9 retain optional work, writing limits, stop-rule distinctions and residual risks. Old one-seed budgeting and accelerators are historical. Accepted compute and minimum-seed contracts remain in their own records. |
| 295–325, EXP-040–046 | Completed development and feasibility decisions, repeated registrations | The eight original headings move into Stage 3, including EXP-047 immediately after EXP-046. The summary links ADR-0044–0050, each experiment, and the advisory review; exact candidates, checkpoints, thresholds, replays, limits and countable envelopes stay there. |
| 326–446, EXP-047 | Permanently discontinued, no scientific branch | Original heading retained in Stage 3 as a compatibility route. ADR-0095, EXP-047 and the retirement log govern disposition. The published protocol and ADR chronology preserve roles, fixed rules, custody and admission history, including ADR-0061 closed without adoption. Unique roadmap chronology is retained through that index and the exact entry snapshot. No new duplicate archive or evidence access. |
| 449–589, EXP-048–056 | Completed behavioral diagnostics, duplicate registrations | Original headings regrouped in Stage 3. Each links the exact ADR, registration, observed branch and limits. Distinguish ordinary execution from inference about oversight, useful absolute readiness from a relative gain, and unqualified controls from evidence about acquisition. |
| 590–621, EXP-057/058/061 with missing EXP-059/060 bridge | Completed, incomplete navigation to evidence | Original headings regrouped in Stage 3. The EXP-059/060 registrations document the two spent-panel descriptive checks that led to the EXP-061 interface. Preserve the EXP-061 explicit/undisclosed distinction, practical margin, controls and result review. |

## Navigation inventory and scientific issues

- The pre-edit tracked-text inventory found 224 matching lines across
  instructions, README, TODO, ADRs, methods, experiment README/config files,
  REGISTRY, logs and source. One explicit incoming plan fragment was found,
  `#24-decision-rules-adr-0002`. Numeric citations use both outer roadmap
  numbers and within-stage subsection numbers. Keep the namespaces and
  headings, and explain that ADR-0012's “§5.4” means §3.4 inside §5. Older
  EXP-003/006/013 text referring to a decision after EXP-005 predates ADR-0013.
- Seven source files include the roadmap in reviewed design path lists:
  `answer_review_run.py`, `instruct_information_run.py`,
  `ordinary_dispatch_run.py`, `direction_replication.py`,
  `lora_components.py`, `lora_directions.py` and `task_boundary.py`.
  The path is unchanged. Historical run guards remain scoped to their
  registered revisions. Preserve revisions, manifests and guard code.
- ADR-0013 records that C failed its T-heldout v2 conjunct and leaves the
  historical B/C priority and other-set readout ambiguity unresolved.
  The early §8 all-model shorthand and original 14B scope are not a
  replacement for the recorded Stage 1 decision. The outdated early
  AGENTS.md project synopsis and compute shorthand coexist with the later
  accepted endpoint and platform decisions. This batch refreshes the §1
  synopsis and leaves the §10 compute shorthand in place. The roadmap
  points to the applicable scientific ADRs.
- EXP-022's F-negative nominates a design packet, not a full factorial
  run. The owner's recorded answer defers that design/execution in favor
  of measurement work. The later EXP-038 cancellation revokes its run
  authority. EXP-047 is permanently discontinued under ADR-0095.
- ADR-0096 supersedes old workflow reviewer eligibility even where a
  local requirement names a model directly. Registered scientific
  roles, including rewriter/judge and EXP-047's historical material roles,
  remain fixed. ADR-0031's bounded diagnostics procedure remains in its
  accepted scope and this maintenance batch releases no scientific work.
- The actual unresolved scientific questions remain the full factorial's
  source/interaction effects, the contributors to W and its raw/chat
  transport, identification of eval-likeness dose, and whether/when a
  model uses evidence about assessment of its own pending answer.
  The plan records these questions without choosing a next experiment.

## EXP-047 historical continuation index

All entries below are preserved scientific or engineering history.
[ADR-0095](../decisions/ADR-0095-retire-exp047.md) governs the permanent stop.

| Decision | Historical scope |
|---|---|
| [ADR-0051](../decisions/ADR-0051-evidence-grounded-context-judgments.md) | Evidence-grounded judgment design and unscored build. |
| [ADR-0052](../decisions/ADR-0052-ai-context-audit-roles.md) | Explicitly separated AI roles after human participation was unavailable. |
| [ADR-0053](../decisions/ADR-0053-procedural-ai-role-separation.md) | Scoped v4 contexts and journals in place of host signature assurance. |
| [ADR-0054](../decisions/ADR-0054-clean-role-context-and-material-allocation.md) | Clean-context material attempt after the spent author stop. |
| [ADR-0055](../decisions/ADR-0055-terra-author-continuation.md) | Terra author in a separate blind-launch and custody route. |
| [ADR-0056](../decisions/ADR-0056-sol-author-continuation.md) | Fresh Sol author and versioned identity binding through seal. |
| [ADR-0057](../decisions/ADR-0057-budgeted-author-selection.md) | Finite first-pass author preselection with the original scientific ceiling and gates. |
| [ADR-0058](../decisions/ADR-0058-context-storage-recovery.md) | Local material storage adjustment after the reader context-size stop. |
| [ADR-0059](../decisions/ADR-0059-interrupted-assembly-recovery.md) | Recover interrupted assembly from the exact author receipt. |
| [ADR-0060](../decisions/ADR-0060-sol-fallback-continuation.md) | One isolated Sol fallback route. |
| [ADR-0061](../decisions/ADR-0061-prospective-fallback-escalation.md) | Prospective escalation, closed without adoption. |
| [ADR-0062](../decisions/ADR-0062-terra-reader-continuation.md) | Terra for both reader tracks in one isolated route. |
| [ADR-0063](../decisions/ADR-0063-exp047-checkpoint-reuse.md) | Same-execution checkpoint reuse and one bounded packet replacement. |
| [ADR-0064](../decisions/ADR-0064-exp047-fallback-flag-clarification.md) | One audit-only route from verified checkpoints and the flagged packet diagnosis. |
| [ADR-0066](../decisions/ADR-0066-exp047-admit-two-fallback-checkpoints.md) | New audit preparation using two verified fallback checkpoints. |
| [ADR-0082](../decisions/ADR-0082-exp047-fixed-spark-path.md) | Fixed Spark route and bounded synthetic batching. |

## Preventing accumulation

The owner's additional instruction extends this maintenance batch to the
active documentation rules. Before the edit, AGENTS.md §4 lacked roadmap,
execution and registration ownership. Section 6 required copying the
experiment rule from the plan and named the plan as the source of the Next
branch. Section 8 required a plan edit and ADR for every “plan change”
without distinguishing scientific change from navigation repair. The
experiment template required a numbered plan step and verbatim copied rule,
and assumed another experiment ID in Next. Those incentives made every
bounded protocol and release look like roadmap content.

ADR-0002's verbatim-threshold requirement applies to its binding historical
rules, not an obligation to put local diagnostic thresholds in the roadmap.
ADR-0009's consistency checks already enforce experiment status agreement,
the STATUS snapshot, owner items for proposed ADRs and secret handling.
There is no roadmap-section or length assertion to remove or replace.
Dated adoption tasks such as ADR-0046/0047 and the EXP-046 launch instructions
in the content-boundary method explain historical plan additions. They
will remain historical, with the launch instructions identified as such.

The changes assign each record its role in AGENTS.md §4, place exact local
rules with each pre-registration in §6 and the template, and require a
roadmap summary update only for a material accepted scientific change.
A concise link can supply continuity for an existing direction.
Superseded summaries are replaced with discoverable source history.
No file-size gate, prospective rule or scientific review is removed.

## 2026-12-01, documentation review handoff

OpenAI Codex coordinator, serving model/family/effort undisclosed. Baseline
offline `make check` at the entry tree passed Ruff and all 1,707 tests.
Static checks retain all 44 earlier heading anchors and 23 numbered
headings. Six incoming Markdown links to the plan resolve, two with
fragments including the unchanged historical §2.4 citation. The touched
records have 200 resolved outbound local links. All 73 ADR and 57 EXP
identifiers in the plan and audit resolve to decision records or REGISTRY.
The revised plan is 799 lines, 7,239 words and 59,350 bytes under `wc`,
from 621 lines, 10,436 words and 80,882 bytes at entry. Short lines and
local headings aid selective reading. These are document counts.

Review from the full entry hash above through this implementation commit.
Use a fresh read-only reviewer with no inherited worker history or personal
memory, following the shared review-step procedure and ADR-0096. Inspect
the committed diff and original permitted documentation evidence. Assess
scientific preservation, historical scope and claim limits, releases,
navigation and selective reading, preservation of information needed for
future research, and whether the updated ownership rules prevent repeated
protocol and authorisation duplication. Check prior coverage where relevant.
Use no scientific run, experimental call, network access, credential
access or restricted/blinded evidence. Return an English verdict with exact
coverage and any required targeted re-review. This is an owner-requested
documentation gate. Disposition: review.

## 2026-12-01, initial independent review and repairs

OpenAI Codex coordinator. The [read-only independent review](2026-12-01-review-research-plan-maintenance.md)
returned FIX-BEFORE-USE on the exact initial implementation head
`075e3913b9cbbbca1f089fdf3436f6592d5cfe36`. Change “separately admitted”
to a conditional scientific release and distinguish it from material
and engineering admission. Deduplicate the pilot contrast prose with
all restrictions retained, label the exact Stage 1 rules historical,
and correct the §1/§10 audit wording. The coordinator also retained the
original DPO prediction, candidate preferences and transfer cell counts
directly in the prospective Stage 4 options. No scientific record changed.

Full offline `make check` at the first implementation passed Ruff lint,
Ruff format and 1,707 tests in 222.81 seconds. Static checks additionally
matched all five Stage 1 decision bullets verbatim and all four factorial
construction rows verbatim. Next: targeted re-review of this repair
commit, including Stage 4 preservation. Disposition: review.

## 2026-12-01, closure

OpenAI Codex coordinator, serving model/family/effort undisclosed.
The [independent re-review](2026-12-01-review-research-plan-maintenance.md#targeted-re-review)
passed `9f796328fa2f051adc26ca958cf6a93ca00a5faa`, with prior coverage
from the entry hash through `075e3913b9cbbbca1f089fdf3436f6592d5cfe36`.
It verified the historical gates, contrast consolidation, audit wording
and prospective Stage 4 details. No full scientific review was due.

The final [research roadmap](../research-plan.md#navigation) is 817 lines,
7,283 words and 59,583 bytes under `wc`. SHA-256:
`7f03ed146dcb2fe12b58ceb5b13f0edacc301bb02c11a64c3fad03de640a81c6`.
No experiment registration, config, result, registry row, code, test,
review procedure or closed scientific log changed. Local path, anchor,
identifier and whitespace checks passed. Full offline `make check`
passed at the implementation head. The scoped `make check` after the
repair and for this close-out passes Ruff and all five repository
consistency tests. No model call, restricted access or scientific
authorisation occurred.

No owner decision arises from the refactor. The existing open scientific
questions remain in the roadmap. Use STATUS and the applicable scoped
release for any later work. This batch has no next task. Disposition: done.
