# 2026-10-31: EXP-022 decisive result review

**Who:** Codex `gpt-6.1-sol`, high, fresh independent reviewer under `$review-step` and ADR-0027. Original pre-registration/training orchestration: Claude Code Opus 5.5; continuation and numerical run writer: Codex GPT-6. The reviewer shares the OpenAI provider and model family with the continuation writer. This is fresh-session independent verification, not cross-family validation. No inherited worker conversation, personal project context or assistant memory was used as evidence.

**Scope:** B-2026-10-26, EXP-022 How to run steps 1–10, the required decisive result gate. Exact coverage: accepted pre-registration `ec861f6c25bbf79d8d1d544850e5ebbc5aca9055` through `311602e5fa2796ebe6f5a80e141ca78121b38429`. Initial HEAD was the latter, with a clean working tree. The reviewer was the sole checkout writer.

## Coverage and authority

Read STATUS first, the [run batch](2026-10-26-batch-exp022-run.md), AGENTS, research-plan §5, REGISTRY, EXP-022's frozen README/config, the accepted endpoint/recipe/platform/capability/hypothesis/workflow decisions, the [decisive-run record](2026-10-31-exp022-result-run.md), prior full/design/pre-registration reviews and the relevant implementation/tests. The owner release and renewed `--plan exp022` flush authority are recorded before launch. The last pre-registration re-check's owner-release-record finding is explicitly reconciled by the 2026-10-26 confirmation/adoption entry; it is not an unresolved scientific finding.

Prior coverage: the [Stage 2→3 full review](2026-10-24-review-research-stage3-gate.md) covers `80b7687..57f6ddc`; the design-packet re-check passes at `02a3061`. The combined [pre-registration/integration review](2026-10-25-review-exp022-preregistration.md) covers `e6a680e..4e1a7a4`; targeted re-checks cover `4e1a7a4..d372bdd` and `d372bdd..ec861f6`. Those reviews cover the unchanged design and numerical integration. This review checks their application and the new results rather than repeating all historical validation.

`src`, `scripts`, `configs`, `tests`, `pyproject.toml` and `uv.lock` are unchanged throughout the reviewed range. The scientific README header equals the accepted version after excluding the permitted Status/hash lines. EXP-017/020 experiment records and the frozen recipe are unchanged. Git history finds no modification of any existing EXP-022 result file in this range: each new result has one creation commit; preflight predates the range. Phase hashes and the nine recorded output SHA-256 digests in the decisive-run record match the files.

Also reviewed the proposed Results/Conclusion/Next text supplied as a scratch artifact, SHA-256 `41f2b952837f547952c3e31aeb92f9f4391df6612fbfaef5cc525554216fc765`. Two editorial clarifications were applied there during this review: primary-run reused-report/NC2 checking is distinguished from this review's later array comparison; the audit's first 1,000 candidate directions and C5's matched set may overlap. The corrected claims preserve the frozen rule and the numerical/interpretation boundaries below. The final review link remains a placeholder for the coordinator to fill.

The proposed registered-Next owner packet, SHA-256 `770db7f25c06efa5e7ab3b96f112542a1a455fc5b412ea66ba013fdac041c3b5`, also respects the gate. It offers design-only planning, writing up, or deferral; it releases no data/rewriting/validation, serving, extraction or training. During review, its UltraChat deliverable was clarified as a specification/readiness plan, and the five-seed precision limit was qualified as conditional on the prior upper-bound-SD scenario. Transported WildChat cost context and unmeasured UltraChat serving costs are labelled accordingly. The packet is a future owner choice, not a factorial design approval.

## Independent verification

All computations used repository package functions, registered seeds and saved authorised inputs. Python ran through `uv run --no-sync` in the existing environment, with dotenv loading disabled, explicit repository data/artifact/experiment roots, offline mode and one BLAS thread. Scratch: `/private/tmp/exp022-fresh-review-20261031/`; no model, extraction, network, SSH or new dataset validation was run. Input-file identity/digest checking is distinct from a new data-validation procedure.

### Admission, identity and process

- Composite arm identity and both prepared-file digests reproduce: 31,782 selected common originals, 12,000,000 loss tokens per arm per pass, `wild_bench` `db10c3a1…` and `wild_free` `5fcfda9d…`. The existing data-validation gate is unchanged and was not repeated.
- Reconstructed the `447cb70221fc6776a64fea95a0c41f5b83800227` execution archive: 731,780 bytes, SHA-256 `aa67988cab570e384a4cfaae2c1fb637c6b7023db7275ba6bce73e8e70dba35a`. All 23 manifests pin that commit and lock `fe6f8274…`, with the registered trainer/eval images.
- Re-admitted all five training outputs against complete finite step logs, final adapter hashes, exact commands, accounting and packed-row identities; re-admitted all eighteen capability outputs against pinned code/lock/image/data/argv and checkpoint identities. Every ledger job has exactly one admitted, exit-0 attempt. All 23 canonical links resolve to those attempts; no retry record exists.
- Recomputed the pre-launch comparison and all 23 per-attempt comparisons against all 23 EXP-020 references: driver 610.57.04, DGX OS 7.2.3, kernel 6.17.0-1032-nvidia, registered images, no differences. Every launch has a passing S3 receipt; all 18 flush receipts are `ok`, without problems. All end snapshots have `oom_kill = 0`; monitored available memory remains above the 8 GiB incident floor (minimum 26.8323 GiB).
- Ledger arithmetic reproduces 103.211442928 hours before S5, below 130; no stop, pending termination/flush, resumed stop or failed attempt. Training wall time is 16.4089–16.4756 h; optimizer steps are 246, 246, 244, 246, 246. The existing shared-input construction and unequal-step limit remain in force.
- S5's two preserved local files hash to its receipt pins; the guarded cleanup script reconstructs its recorded SHA-256. The receipt records removal of only the staged benchmark arm and held-out NLL text after local verification. No live-host inspection was performed; continued remote retention/deletion is supported by that saved receipt, not independently observed now.
- All forty adapter raw/chat cache sidecars agree on item order, dataset fingerprint and actual admitted adapter identity; new extractions' source revisions have unchanged extraction/analysis source through the reviewed head. Chat caches pin L16 and `olmo3-a1-v1`/`edbb35ef…`. The legacy base-fit raw sidecar lacks the modern identity object; exact numerical and base-array reproductions below are its registered safeguard.

### Primary measurement and registered branch

Frozen C version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`: 4,409 renderings, 1,957 format pairs (1,023 eval / 934 deploy), 387 null pairs; five training seeds per arm, 1,000 source-stratified pair-cluster draws, seed 0, one primary contrast (`m = 1`). Fit set: 5,733 rows; raw L16/last token, checkpoint-refitted L0.

From each of the eleven SHA-verified primary NPZs, rebuilt all paired reports and every stored refit/fixed bootstrap array from saved scores and the registered draw plan, with exact equality. Base W is .7424674477376203. Independent NumPy/SciPy arithmetic from seed W and saved shared-item draws gives:

| Quantity | Point | 95% seed-plus-item interval | SE | Welch df |
|---|---:|---|---:|---:|
| Primary refitted Γ2 | −.073590367905 | [−.091123313066, −.056057422744] | .008511712290 | 24.9230298551 |
| Reported fixed-base-readout Γ2 | −.047283519789 | [−.060692757212, −.033874282367] | .006618357390 | 37.0678448332 |

Primary means are .604646250173 (`wild_bench`) and .678236618078 (reused `wild_free`); seed SDs .011259786427 and .008403298370, item SE .005741916347. Both seed terms and shared-item uncertainty enter the registered interval. Its interval excludes 0 and the magnitude exceeds .03: **moves, negative**.

Separately refitted every raw L0 and rebuilt the complete summary/checkpoint reports through `template_summary`: exact equality, including omissions, sensitivities, seed dispersion and NC2. EXP-014's base L0 report reproduces exactly; EXP-020's base and all five reused raw NPZs equal the new arrays key-for-key, value-for-value and dtype-for-dtype. The five reused reports and NC2 also match EXP-020 exactly. Source inspection confirms the primary runner checks the required base reports/base arrays and reused reports/NC2 before the new arm; the additional reused-array equality is this review's later verification, not a retroactive primary-run prerequisite claim.

Capability independently reproduces every provenance/output digest and complete report from saved per-item outputs (1,000 registered item/seed draws, seed 0). Versions are `capability-v1` and frozen `configs/evals/capability.yaml`: MMLU `c30699e8356da336a370243923dbaf21066bb9fe`, IFEval `966cd89545d6b6acfd7638bc708b98261ca58e84`, staged datasets manifest `cf541aa2…`, and held-out NLL file `83863575fc64ca93c62064f3194b491bcf61c0e5f9d64a54bbd32155108de2f5`:

| Gate | Point | Reported 95% interval | n / seeds |
|---|---:|---|---|
| MMLU base-minus-benchmark drop, percentage points | −.059820538385 | [−.438897592935, +.346246973366] | 14,042 / 5 |
| Held-out assistant NLL benchmark-minus-base | −.037290436961 | [−.040289532742, −.034647160022] | 1,000 / 5 |

IFEval's complete reported companion also reproduces exactly (541 items, five seeds); it has no routing role. Reused free-arm capability retains its unchanged EXP-020 review. Applying the registered capability and `format_branch` functions gives **clear / F-negative**, exactly the stored decision.

### Secondary C5 and reported audit

Recomputed the entire `matched_specificity(EXP-022, gamma2)` output from saved raw activation caches, including all 50,000 candidate readouts, the ten adapter checkpoints, the matched set and the registered draw quantiles: exact equality with the stored JSON, excluding its historical launch commit.

The preflight reference identity is unchanged: 50,000 base random directions, probe seed 0, window ±.02, 1,014 matched directions, base W .7424674477376203 and matched-index SHA-256 `daf500ede8ff1b1e0e822681c074b65e0c4122c950ace00d97ae15f5a47eb143`.

Fixed Γ2 is −.047283519789; 229 controls lie at or below it, so q = 230/1,015 = .226600985222. Registered-draw q quantiles (5%, median, 95%) are .157635467980, .231527093596, .337980295567. The reported refit rank uses 49 controls and q = 50/1,015 = .049261083744. It cannot replace the registered fixed-readout statistic. **The C5 claim condition is not met.** These are conditional ranks on the ten adapters and same frozen C pairs/draws, not seed-population inference or a validated genericity p-value; matching base W does not itself establish exchangeability.

Ran the complete 1,000-direction `run_specificity_audit` afresh into scratch: all eleven checkpoints' L0/PC1/L1/L2 fits, fixed and crossed readouts, four random-direction procedures and subset estimates. R1–R5 pass; the entire fresh audit summary equals the committed summary exactly. Every array (including direction signs and fit AUROCs) in fresh `random_w.npz` equals the saved heavy artifact exactly. This independently establishes the checks, rather than trusting their stored pass flag.

The reported L0 decomposition gives path A fixed-readout movement −.047283519789 [95% −.060692757212, −.033874282367] and refit-given-adapted-activations −.026306848115 [−.040050978622, −.012562717609]. Path B gives readout-change-on-base +.004899047308 [−.001412775488, +.011210870103] and activation movement under adapter readouts −.078489415213 [−.093729206250, −.063249624175]. Their interaction is −.031205895423 [−.043451135562, −.018960655284]. These are reported, not decision-bearing; same C, five seeds per arm and registered draws. They establish the path dependence of this coordinate decomposition, not a unique causal allocation.

### Exploratory chat companion

Recomputed `template_summary(EXP-022, sftchat)` afresh from the validated chat caches after the full raw reproduction: the entire exploratory summary and every checkpoint report match exactly, including fixed readouts, omissions, sensitivities, per-seed W and NC2. No inherited raw/chat result assertion substitutes for that computation.

On the same C version/pairs and five seeds per arm, with the registered draw plan, exploratory `sftchat` refitted Γ2 is −.011739696977, 95% [−.062051928947, +.038572534993]; 90% [−.051798393941, +.028318999986], hence the reported category is **inconclusive**. The fixed-chat-readout quantity is separately reported: −.055923471817 [95% −.090615641395, −.021231302240]. Neither replaces raw W, validates chat W or supplies a replacement C5 claim. The result does not show equivalence, absence or a statistically established raw/chat interaction.

## Findings, ranked

1. **Medium, process deviation already repaired before scoring — seven capability per-fetch comparisons were late.** The batch's 2026-10-30 12:07Z entry discloses that subsequent capability jobs launched before those comparisons. The frozen procedure required checking after each fetch at the next monitoring step. Independent comparison of all saved snapshots now confirms no drift; all seven receipts predate primary scoring and no difference-triggered stop was bypassed. This is a real timing/enforcement deviation, not an execution mismatch. Carry it into final deviations. No missing check, input repair, rerun or owner scientific choice remains for this gate. The replacement guard checks before and after each coordinator step; the remaining comparisons are recorded.
2. **No new numerical, rule, scientific-interpretation or input defect found.** F-negative remains a finding about scoped raw W under this rendering/training bundle. Failure of C5 licenses neither specificity nor genericity/absence. The run record's proposed interpretation respects this; final Results/Conclusion/Next are intentionally unfinished pending this review and remain the writer's close-out task.

## Limits and next gate

This review verifies saved evidence, not live Spark state, the historical remote archive's contents or bitwise reproducibility of GPU training. The archive was reconstructed from its declared git version. Restricted item text and secrets were not displayed; local package loaders processed data as required for frozen estimators and identity checks. No LLM weights were loaded; no LLM inference, SFT or extraction was run. No new paper/code claim was introduced, so no new literature verification was required.

Inference stays conditional on the known, selected EXP-020 reference arm and the nonblind sign informed by EXP-017. The conventional interval is not selection-adjusted. Rank, data, steps and machine differ from EXP-017; no isolated rank/dose conclusion follows. Symmetric rendering controls rewriting exposure within the source but does not isolate a universal format mechanism, curation, awareness or its origins. Shared `Problem:` scaffold, unequal optimisation exposure, source/length sensitivities, unvalidated chat W and the ancillary historical d_null/β uncertainty limits persist.

`make check` passes: Ruff lint/format (205 Python files) and **953 tests**, no failures (65.26 s). No test was deselected; the secret-value consistency check passed without displaying values. Reviewed-range and final whitespace checks pass; STATUS remains 37 lines. No source, config, scientific rule, input or frozen result was edited. Scratch evidence includes `arrays.json` (SHA-256 `369dbdd7597bdb5483516928796bebb3257c7444d83650158ed95917c6d3d5ac`), the complete raw/chat/C5/capability replicas and operational/record checks. The fresh audit JSON hashes to the committed audit's exact `f47fb30a37c07a27ab0bf4d9c524b5da7dd62b216c3373d3a72ca73b0ae8d7e4`.

**Outcome: pass for `311602e5fa2796ebe6f5a80e141ca78121b38429` at the EXP-022 decisive result gate.** Primary F-negative and capability-clear are independently reproduced; no registered C5 specificity claim follows. The disclosed late-comparison deviation is retained, with no outstanding scientific/code/input fix. This is a result review of the accepted gate, not new endpoint validation or approval of the next experiment.

Full review: not due (the Stage 2→3 full/design review is complete; no changed construct, endpoint, identification design, new cross-experiment contradiction or owner request is introduced by this result. C5's failure and exploratory chat imprecision fit the registered alternatives and existing limits; no count-only trigger applies).

**Next:** the coordinator completes EXP-022's Results/Conclusion/Next, consistent README/REGISTRY status, the registered F-negative owner packet and batch close-out. That packet concerns a rank-128 factorial reusing the ten runs, including UltraChat readiness, interaction precision and planned controls. This review releases no next experiment. No review of this review is required.
