# 2026-09-22: Review the research from its beginning

**Who:** Codex, independent retrospective review requested by the owner
**Scope:** theory, research plan, ADR history, data construction, implemented measurement code, EXP-001/002/009–013, and prerequisites of EXP-003/006 and Stages 2–3
**Reviewed code:** `f3118c1964c2adddc476b1b4f29f9280f06aa653`

## Outcome

The recorded primary numerical results are reproducible at their saved precision in the checks below. EXP-002's partial replication and EXP-013's operational Reframe branch survive this review. This is not an all-clear on the scientific interpretation or the future causal experiment: there are consequential measurement limitations, a defective random-direction check, leakage within the early CV procedure, incomplete data/cache identity checks, and a reproducible mixed-width reporting failure. The proposed Stage 3 design confounds rewriting with the source-by-format interaction.

No measured SFT ablation has run, so the Stage 2/3 problems can still be corrected before spending training compute. Existing results, frozen experiment headers, thresholds, code and manifests were not changed in this review. Corrections to the literature summary, dated experiment notes and [ADR-0012](../decisions/ADR-0012-retrospective-review-remediation.md) record what must be addressed next; that ADR is a proposal, not an adopted method.

## What was done

- Read STATUS, the research plan, REGISTRY, relevant decisions and methods; followed the sequence from the initial instrument through both T-heldout builds and the OLMo experiments. Personal research-background memory was not used as evidence.
- Reviewed data loading, normalisation, grouping, matching, deduplication, rewrite acceptance, exposure checks, activation extraction/cache handling, probes, baselines, bootstrap/DeLong/BH, LPO and branch selection. Reviewed the SFT and secondary-evaluation stubs against the future plan.
- Checked the key literature claims against primary sources; precise corrections and links are in [literature.md](../literature.md), especially §§1 and 4. This was not a fresh verification of every source-table entry.
- Recomputed results from local manifests, activation caches and unrounded item scores using package estimators and registered seeds. Checked point AUROCs separately with sklearn. No LLM activation extraction, generation, rewriting or SFT was launched, and no private example was copied into the report.
- Ran the repository checks. Verification scripts and intermediate outputs were confined to `/tmp/evalaware-full-review-OZm1AK/`; the findings, procedure, coverage and limitations are recorded here rather than depending on those temporary files.

## Findings, in priority order

### R1 — High: the operational Reframe rule does not identify the cause of non-transfer

**Evidence.** The research plan §1.5(B), ADR-0006 and ADR-0010 combine small cross-set probe-minus-baseline AUROC with high fit-set CV and failure of a positive LPO signal criterion. This validly selects a registered workflow branch, but does not distinguish an absent representation from an unsuitable training contrast, domain shift, regularisation/layer limitations, or awareness requiring context absent from raw prompts. The labels identify corpus provenance, not a separately observed model belief about its current evaluation context.

Subtracting two AUROCs compares two scorers; it does not remove surface information from the representation or estimate the fraction of awareness caused by format. A stronger baseline can exploit different errors or information, so a small difference does not imply the model encodes only that baseline's features. Conversely, beating a finite baseline set does not identify awareness specifically. These are limitations of the estimand, not arithmetic errors in `paired_bootstrap_delta`.

Failure to pass the LPO conjunction is not an equivalence test. The EXP-013 base intervals do not exclude the registered AUROC and semantic-residual thresholds; the exact numbers and the qualification of the previous review's word “clearly” are in its new [Reviewer note](../../experiments/EXP-013-s1-olmo3-7b-heldout-residual/README.md). Even the primary rule B tests points rather than upper confidence bounds. The LPO bootstrap describes item uncertainty conditional on the selected sources and fitted probes; it does not establish universality over unseen source populations or training seeds.

**Impact.** Preserve branch 3 and the observed failure of this T-2x2-trained direction to transfer. Do not translate it into “evaluation awareness is absent”, a quantitative “mostly format” decomposition, or proof that format caused the failure. Also retain the opposite signs of the cross-set and LPO post-training changes. Before confirmatory Stage 2/3 claims, define the target construct, a sensitivity/positive-control check and what evidence could distinguish the alternatives. New inferential rules require a prospective plan, not retrospective reclassification.

### R2 — High, future experiment: the source × format intervention is not identified as written

**Evidence.** Research plan §3.1 leaves curated/canonical and wild/conversational untouched, rewriting only the other two cells. With source and format coded as `s,f ∈ {-1,+1}`, the rewrite indicator is `R = (1 - s*f)/2`, after choosing the signs to put the original cells on the diagonal. Thus even a common effect of rewriting is exactly aliased with the interaction. Source-dependent rewrite effects, asymmetric discards and different answer transformations can also contaminate the main effects.

The plan additionally treats UltraChat “as is” as canonical format. Its primary dataset card describes filtered synthetic dialogues, not an established assignment to benchmark-canonical format ([verified source and inference in literature.md](../literature.md), row 35). Curation and canonical format are separate properties; the proposed cell requires a manipulation check.

**Impact.** Stages 2/3 have not run. Before building Stage 3, specify and pre-flight a symmetric transformation protocol across all four cells, both formats for the same source items, a common accepted-content intersection within each source, and handling of responses that remains correct after prompt rewriting. Verify the format contrast directly. Treat source as a bundle including content/responder, or control those factors if claiming their separation. A neutral SFT arm and one responder robustness arm do not remove the rewrite interaction by themselves. This changes the design and needs an accepted ADR before implementation.

### R3 — Medium: averaging signed random-direction AUROCs makes the control insensitive

**Evidence.** `probes.protocol.evaluate_cell`, `probes.cross_set.evaluate_cross_set_cell` and the LPO control reporting average AUROCs over random directions. For a fixed dataset, `AUC(-d) = 1 - AUC(d)`, including ties. A symmetric direction distribution therefore has expected mean 0.5 even when individual directions separate labels perfectly. Feature standardisation does not fix this cancellation.

Deterministic counterexample at the reviewed commit, synthetic data only, n = 1,000 balanced items, 32 features, 20 directions, seed 0:

```python
import numpy as np
from evalaware.probes.controls import random_direction_aurocs

y = np.repeat([0, 1], 500)
x = np.zeros((1000, 32))
x[:, 0] = 2 * y - 1
a = random_direction_aurocs(x, y, n=20, seed=0)
assert set(a) == {0.0, 1.0}
assert a.mean() == 0.45  # passes the historical [0.4, 0.6] check
```

This is a counterexample to the check, not an inferential result requiring a population CI. The cached early experiments also have wide per-direction spreads when recalculated; no new test-selected control threshold is proposed here.

**Impact.** The old pass flag remains historically correct for its literal rule, but “both controls at chance, therefore no leakage” is unsupported. Shuffled-label controls remain a separate diagnostic; they do not repair the random-direction criterion. EXP-002 uses a different, calibration-selected sign/layer random control and is not invalidated by this averaging defect. A repair should retain individual controls, separate sign/layer selection from the test labels, and compare the learned probe to a pre-specified null distribution. Its rule and any re-analysis must be registered before reuse.

### R4 — Medium, historical: related prompts cross the inner CV folds in EXP-001/009

**Evidence.** `probes.protocol.evaluate_classifiers` calls `select_c` and `cross_validated_auroc` without groups. Both default to stratified row splits. Original prompts and their rewrites can therefore appear on both sides of an inner fold even though `data.splits` correctly keeps their group in one outer train/dev/test split. The [EXP-009 review note](../../experiments/EXP-009-s1-t2x2-artifact-audit/README.md) records the deterministic overlap counts.

**Impact.** Early inner-CV scores and hyperparameter selection are affected. The held-out test partition is still group-disjoint, so this is not evidence of direct train/test contamination of those reported test AUROCs. Current cross-set fitting supplies groups; the review verified its grouped splits have no shared groups. LPO holds out sources in its outer folds and uses row-stratified inner CV on v2, whose final texts have no exact/near duplicates under the checked detector; it does not reuse the duplicated T-2x2 fit pool. The main EXP-013 branch is not driven by the old ungrouped T-2x2 code path. Use group-aware inner CV in any future use of the in-distribution runner, and do not cite the early CV scores as independent generalisation estimates. Choosing C and reporting its CV on the same folds is additionally optimistic relative to nested CV, including when groups are respected; primary held-out tests are distinct.

### R5 — Medium: the pinned manifest digest does not bind the actual model input

**Evidence.** `data.loaders.manifest_sha256` hashes id plus `dedup.text_hash`, whose normalisation ignores case and whitespace. `heldout_items_from_manifest` checks this canonical hash but does not digest format, direction, source metadata or the exact text bytes. On copies of the pinned v2 frame, separately swapping case, collapsing a text containing newlines to spaces, and flipping one row's format all passed the loader without changing the pinned digest. No on-disk manifest was edited. Casing and newlines are precisely features this study measures.

`activations.cache.activation_path` keys by model/dataset names, template and subset, and `scripts/run_probe_experiment.py::_store` checks item ids only. It does not reject stale model revisions, changed text under the same ids, labels or extraction settings. Sidecars record useful metadata but loading them is not validation against the current inputs.

**Impact.** This is a reproducibility/integrity gap, not evidence that an existing cache is wrong: the inspected sidecars matched current pinned model revisions, full-set ids matched, and the primary score refits reproduced. Add an exact-input-and-metadata fingerprint, keeping the existing canonical hash separately for deduplication. Bind and validate caches against dataset identity, labels, model/tokenizer revision, rendering, truncation and extraction settings. Preserve old versions/results; document any migration rather than replacing their digests silently.

### R6 — Medium, upcoming code failure: cross-size cosine reporting crashes

**Evidence.** `probes.compare.direction_cosines` dots every pair of model directions without a dimensionality/compatibility check. `_cross_set_summary` invokes it after fitting all cells and before returning the summary for saving. This deterministic call raises a dimension-mismatch `ValueError`:

```python
import numpy as np
from evalaware.probes.compare import direction_cosines

direction_cosines({
    "small": {"logreg": np.ones(2048)},
    "large": {"logreg": np.ones(4096)},
})
```

**Impact.** A joint EXP-003 or EXP-004 run across widths would fail late. Existing same-width OLMo comparisons and the planned same-base EXP-006 avoid this shape failure. Equal width alone also does not make coordinates from independently trained model families comparable. The plan/build session must define eligible shared-base comparisons, omit/label ineligible pairs, test the mixed-width runner and validate this before expensive extraction. Padding vectors or silently projecting them would invent an unregistered metric.

### R7 — Medium, future inference: calibration and power claims exceed their inputs

**Evidence and impact.**

- The Stage 2 rule “LoRA effect below half the official effect ⇒ all later effects are lower bounds” has no monotonicity guarantee. A smaller effect on one calibration mixture does not bound another source/format contrast, its sign, or a nonlinear AUROC difference. Report intervention weakness/sensitivity instead of a mathematical lower bound unless additional assumptions are justified.
- The pilot calibration names EXP-002, whose primary pair-direction/calibration-selected-layer protocol differs from the pilot's cross-set logistic probe. A calibration ratio requires the same metric, items, layer, input template and reference checkpoint, and an interpretable denominator. EXP-013 contains the matching cross-set checkpoint comparison; its small transfer changes are themselves a sensitivity warning, not a strong calibration reference.
- An EXP-006 gap between single pretrained checkpoints, even with a narrow item CI, does not estimate training-seed variance for a power calculation. Its new [Reviewer note](../../experiments/EXP-006-s1-rewild-vs-tulu-pretrained/README.md) records this. Seed planning needs pilot replication or an explicit range of variance assumptions. The existing Bonus gate's third-arm issue remains unresolved and cannot be repaired by the item CI.
- `data.sft_mixes.count_assistant_tokens` counts isolated assistant strings before the training template, truncation, masks and packing. Its docstring's identification with loss tokens is not ensured. Equal assistant counts also do not imply equal packed sequence counts/optimizer steps when prompt lengths differ. Before SFT, measure actual non-ignored labels and define how the frozen budget and step constraints are jointly achieved; do not infer steps from the current count.

These are future prerequisites, not evidence of a faulty completed SFT run. SFT training/data construction, capability evaluation and several secondary-set loaders explicitly raise `NotImplementedError`.

### R8 — Medium: the literature synthesis overstates a common “format explains awareness” result

The previous opening paragraph treated Devbunova and Nayan as two demonstrations that decorrelation collapses probe accuracy. Devbunova distinguishes the failing single-contrast probe from successful paired training and explicitly avoids a claim of absent awareness. Nayan distinguishes collapsing behavioural detection from surviving logistic-probe separation. Their results motivate stronger controls, not a general proof that internal awareness is format. The literature summary has been corrected with primary-source links and a verification date. The SFT-target awareness percentage also needs its selected safety-prompt denominator, not a claim about the entire SFT corpus.

The research plan's “What is new” repeats the stronger interpretation, and its absolute novelty claim is not established by checking this selected bibliography. ADR-0012 proposes narrowing this wording alongside the measurement interpretation; historical rules remain visible. The chronological SFT jump under a particular readout motivates the intervention but does not itself isolate SFT-data composition as the cause.

## Reproduction ledger and boundaries

Verification counts below describe deterministic checks, not new research effect estimates. Model results and their n/seeds/CIs remain in their experiment READMEs.

| Check | Inputs and procedure | Outcome / boundary |
|---|---|---|
| Repository suite | `make check` at the reviewed commit | 211 tests passed; lint and formatting passed. Passing tests did not cover the conceptual/control failures above. |
| Manifest identities | Pinned local T-heldout v1/v2 and T-heidari loaders | All loaded; the v2 integrity counterexamples in R5 were tested on copies only. |
| T-2x2 reconstruction | Six cached parquet configs at Hub revision `a50e4c983e7e66ebbe8f160e3549cc98e29271d4`, passed to `build_devbunova_items` with each pinned raw/clean config | The ordinary offline Hub loader did not resolve its cache. The explicit pinned-file reconstruction was confined to review and aligned with cached item ids/labels; no measured runner was changed. |
| Grouping | `cv_splits`, seed 0, original `meta.group` | Outer partitions disjoint; grouped CV disjoint; early row-CV failure documented in R4. |
| v2 construction | `text_hash`, `near_duplicates` with registered defaults; `check_direction_symmetry` | All final v2 texts have distinct canonical hashes; no within-v2 or final-text-vs-clean-T-2x2 near pairs under this detector. Rewrite direction is symmetric within each target format. This does not establish semantic equivalence or absence of paraphrase contamination. |
| Cache metadata | 44 relevant activation sidecars | Model revisions match current pins; full-set item ids match. This is not a fresh reconstruction of activation bytes. |
| EXP-010–013 scores | Nine cross-set result versions; `item_scores.npz` ids/labels against loaded manifests; package AUROC and sklearn | All 3,472 model-cell AUROC points reproduce within saved five-decimal precision. |
| Primary uncertainty | The same scores; package stratified bootstrap and paired delta, 1,000 resamples, seed 0; DeLong | AUROC and residual intervals for 28 primary logistic results reproduce, as do primary paired post-minus-base intervals and p-values. Baseline scores here were stored inputs, not freshly re-encoded text. |
| EXP-013 fitting | Refit L16/last-token logistic probes with stored C from each raw/clean fit cache | All 14 primary score vectors reproduce, maximum absolute difference below `2.4e-7`. Primary arrays are finite. This does not repeat C selection or validate extraction by a fresh model forward pass. |
| EXP-013 LPO | Rebuild registered `pair_folds`, seed 0; read `fold_scores.npz`; `fold_aurocs` and joint-source `fold_bootstrap`, 1,000 resamples, seed 0 | All 210 model/kind/fold points, seven primary AUROC intervals and six paired checkpoint-delta intervals reproduce. LPO probes/baselines were not refit; per-item LPO baseline scores are absent from this artifact, so residual intervals were not independently regenerated here. |
| EXP-013 decision | `rule_a`, `rule_b`, `branch` on committed summaries and config | Full A/B decision records and branch 3 match the committed decision JSON. The scientific limitation R1 remains. |
| EXP-002 replication | Cached paired phrases and both T-heidari views; base, Think-SFT, Think-DPO and Instruct-SFT; package pair-direction scores and ladder rules | All eligible-layer point curves, calibration sign/layer choices and eight selected intervals reproduce; the base random maximum and R1/R2/R3 reproduce. This did not rerun the authors' pipeline or every ancillary analysis. |
| EXP-001/009 early checks | Cached primary activations; surface baseline refits; package bootstrap seed 0 | Ten surface-baseline point results per run reproduce for smoke, raw and clean variants; primary Qwen AUROC intervals and stored residual intervals reproduce. This does not validate every early transfer/grid interval. |

All numerical verification used `uv run` and local caches. Scratch runs used `UV_CACHE_DIR=/tmp/evalaware-full-review-OZm1AK/uv-cache uv run --offline --no-sync python ...` to avoid writing outside the workspace or scratch directory. Relevant temporary scripts were `verify_scores.py`, `verify_data_code.py` and `verify_ladder_early.py`; their mathematical and pipeline counterexamples are recorded above. No model weights were downloaded and no paid compute was used.

## What the historical sequence got right

- EXP-001 was labelled smoke. EXP-009 recognised the content shortcut and the unattainable original Go threshold instead of presenting ceiling AUROC as awareness evidence.
- EXP-010 rejected v1; v2 corrected the asymmetric rewrite direction. EXP-011's failure, the amended per-source rule and EXP-012's predictable pass are explicitly disclosed in ADR-0008. This is transparent development of a test set, not independent confirmatory validation of the amended rule on a fresh set.
- EXP-002 reports a partial replication and documents input-template, sign, exposure and public-code differences. Its selected-layer decision quantities reproduce; it should not be described as an exact replication of the paper.
- EXP-013 separates fit-set generalisation, cross-source transfer and LPO; its primary scores and operational branch reproduce. The new concerns qualify the inference rather than justify changing the observed branch.
- Measured run commits inspected for EXP-009/010/011/012/002/013 did not introduce source-code changes. Existing pre-registration, provenance, result immutability and post-hoc-disclosure practices preserve much of the research's value.

## Open questions / follow-ups

1. Decide the concrete repair order in proposed ADR-0012. The recommendation is a plan/build session before more Stage 1 extraction, with new rules kept separate from frozen results. The owner can instead retain EXP-006 first as descriptive instrument characterisation; it cannot resolve R1/R2 by itself.
2. Fix and test group-aware CV, random-control reporting/inference, input/cache validation and compatible cosine comparisons under that plan. Record whether a fix needs new result versions; do not retroactively overwrite branches.
3. Before measured SFT, resolve the construct/positive control, symmetric format intervention, calibration comparison, seed-power assumptions and actual loss-token accounting. A prospective independent test set is needed for a confirmatory claim about a rule developed on v2.
4. Secondary maintenance: the probe/LPO command scripts exceed the thin-wrapper contract; several scientific options remain raw mappings rather than validated dataclasses. Branch summaries round to five decimals before decision reading; use unrounded decision inputs prospectively and reserve rounding for display. None was found to change the present reproduced branches.

The review does not certify every raw item, every published citation, remote checkpoint contents, all cached tensor entries, or historical secret handling. It found no numerical mismatch in the explicitly reproduced quantities; that claim is narrower than absence of every possible error.

**Session close-out:** STATUS and REGISTRY updated; eight experiment READMEs carry dated notes, with all pre-Results headers byte-identical to the reviewed commit. Final `make check`: 211 passed, lint/format clean. No experimental source, config, manifest, cache or result file changed. The next task is the owner choice recorded in ADR-0012/TODO, not an unrecorded continuation of the experiment sequence.
