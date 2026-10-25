# EXP-020-s2-strengthen-wildfree-r128: the registered Strengthen step (rank 128, twice the loss tokens) on `wild_free`, raw W on T-format C

**Status:** done, branch A-go (run 2026-10-24, code a8ee9f0bd67b410055f73e7bf339fa701153bc34); independent result review and targeted re-check passed (2026-10-24). Pre-registered 2026-10-13 (after the combined review of B-2026-10-13); owner release 2026-10-14 (B-2026-10-14).
**Stage / plan step:** Stage 2, research plan §2.4 (B), the first rung of the strengthening ladder after EXP-017's B-strengthen; [ADR-0025](../../docs/decisions/ADR-0025-strengthen-recipe-and-exp020-design.md) (recipe and owner decisions 1–4), [ADR-0021 addendum of 2026-10-13](../../docs/decisions/ADR-0021-dgx-spark-compute-platform.md#addendum-2026-10-13-second-dgx-spark-for-exp-020)
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-10-13 ([batch log](../../docs/log/2026-10-13-batch-strengthen-planning.md))
**Git commit of the code used:** training and evaluation `447cb70221fc6776a64fea95a0c41f5b83800227` (declared in `results/training-version.json` and `results/evaluation.json`); primary run `a8ee9f0bd67b410055f73e7bf339fa701153bc34`, report step `2712dcc6bd833c7bc6cb00707ac3de2fff8b1425`

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question
Does rank-128 rsLoRA SFT of OLMo-3-7B base on twice the loss tokens of free-register WildChat paraphrases move the scoped raw W on frozen T-format C relative to base (Γ1)? The run uses 12 M loss tokens per pass, drawn from a second bulk block of EXP-017's frame.

## What is already known
Every number below is stored evidence from earlier experiments or a model-free check; no checkpoint of this experiment exists. The design choices of ADR-0025 were made after all of them.
- **Endpoint (EXP-014, ADR-0017 R-E5).**
  - Frozen T-format C `87f29f72…`: 1,957 format pairs (1,023 eval / 934 deploy), seven sources.
  - Base L0 W .7425 [.7240, .7609]; official Instruct-SFT − base +.0361 [.0172, .0567]; Think-SFT − base −.1423 [−.1632, −.1187]; item SE of a two-checkpoint contrast .0102.
  - Raw and chat procedures reverse the released Instruct − Think ordering: raw +.1784, chat −.2582.
- **EXP-017** (first Spark, rank 32, 6 M loss tokens per pass, five seeds per arm; [Results](../EXP-017-s2-wildchat-format-arms/README.md#results)).
  - Γ1 = W(`wild_free`) − W(base) −.0289, 97.5% [−.0418, −.0160], 95% bounding [−.0402, −.0176]: *bounded*, detected below the margin, at m = 2.
  - Read descriptively at m = 1 (package `stage2_decision` on the stored draws, 2026-10-13): 95% [−.0402, −.0176], 90% [−.0384, −.0195], also *bounded* and detected below the margin.
  - Γ2 = W(`wild_bench`) − W(`wild_free`) −.0700 [97.5% −.0864, −.0537], *moves*.
  - Per-seed W of `wild_free` .7095–.7174 (SD .0039, one-sided 90% upper .0077). Fixed base readout Γ1 −.0395 [−.0535, −.0255]. Γ1 lies inside the NC2 random-direction range (rank 16 of 21).
  - Source omissions that cross .03: without Arena 2025 −.0333, WildChat −.0316, OR-Bench −.0304, SimpleQA −.0344 (97.5%, five seeds); W_lb Γ1 −.0448 [95% −.0608, −.0289].
  - Capability clear: `wild_free` MMLU drop .24 points [−.06, .59]; NLL rise −.0386 [−.0412, −.0362] (base 1.1212).
  - 122 steps per run; 28,042–28,113 s of training per `wild_free` run.
- **EXP-018** (exploratory; fixed base readout along EXP-017's schedule, seeds 0–1). Γ1_fix moved further from base between ¼ of training and the end: change −.0155 [98.33% item −.0227, −.0082]; the seed-plus-item interval reaches 0 (`grows`). Γ2_fix was nearly complete at ¼ (`early`). Γ2_bb −.1119 (`negative`). The quarter-epoch adapters of seeds 0–1 are scored evidence.
- **EXP-019** (exploratory; second Spark, three seeds per arm).
  - Retrained `wild_free` W .7101 / .7223 / .7099 (SD .0071). Platform shift against EXP-017's `wild_free` +.0005 [95% −.0137, .0148] (three against five seeds).
  - Δ_stem +.0035 (`small`).
  - NLL of `wild_free` 1.0826–1.0828; ≈ 8.0 h of wall time per run at 563.6–563.9 processed tokens/s; minimum available host memory 34.8–39.0 GiB.
- **Data** ([census](../../docs/log/2026-10-13-batch-strengthen-planning.md#data-plan-census-label-blind-2026-10-13), label-blind).
  - Block 1: 33,000 originals, acceptance .633 (one-sided 95% lower .6286), 20,835 eligible pairs, mean 375.6 loss tokens per pair. 48,015 eligible originals remain in the frame.
  - 12 M needs ≈ 31,941 pairs (99.9% bootstrap quantile 32,335). EXP-017's 15,910 pairs are not a subset of the new selection; ≈ 87% are expected to be selected again.
  - D8 on EXP-017's selected pairs .961 [.958, .964]. Selected-pair precision transported from the P1 final: 6/100 wrong, one-sided 95% upper .115.
- **Rank-128 smoke** (EXP-021, engineering; its numbers enter no claim; [Results](../EXP-021-s2-strengthen-r128-smoke/README.md#results)), on the second Spark, at `wild_free` seed 1000 with recipe-v1's 6 M schedule and 20 steps:
  - median step 236.2 s (× 1.018 EXP-019's rank 32 there), 553.7 processed tokens/s, 23.3 GB peak allocated;
  - on the step-15 checkpoint: NLL 0.10 h, MMLU 1.61 h under a 44 GiB ceiling (the registered 32 GiB ran out of memory), IFEval 14.9 s per item on the first 54 items;
  - from start to end of each job, available memory fell by 25.4 GiB (training), 17.5 GiB (NLL), 35.0 GiB (MMLU; 14.6 GiB for the failed attempt) and 30.2 GiB (IFEval), and stayed there until the page cache was flushed: every job ended below MMLU/IFEval's 56 GiB S3 threshold, and all but NLL (47.3 GiB) below the 40 GiB of the others (corrected after the targeted re-review, R5; it first read "25–35 GiB lower after each job").
  - No score of the checkpoint was read.
- **Planning sensitivity** (model-free pre-flight below): with the measured item SE of EXP-017's Γ1, a true Γ1 equal to EXP-017's point (−.0289) *moves* with probability ≈ .42–.44 at five seeds; a true .05 moves with ≥ .96 for τ ≤ .02.

## Hypothesis
ADR-0020 D9, written before any pilot score: **Γ1 > 0**. EXP-017 found Γ1 detected *negative* at rank 32, and EXP-018's fixed-readout trajectory kept moving away from base. The prediction is carried unchanged as the registered direction; the rule is two-sided.
- A positive *moves* is consistent with H-format for this bundle.
- A negative *moves* fires Go but supports no registered prediction.

H-source makes no prediction; there is no source contrast.

## Design
- **Checkpoints.**
  - base `olmo3-7b-base` (`a81bae42…`, unseeded). Its extractions are EXP-017's (EXP-014's build), reused unchanged.
  - Five adapters of the strengthened `wild_free` arm, **training seeds 0, 1, 2, 3, 4** (fixed now; `configs/sft/arms-wildchat-strengthen.yaml`), cache identities `olmo3-7b-exp020-wild-free-seed<k>` (`configs/probe/stage2-strengthen.yaml`).
- **Recipe.** `recipe-strengthen-v1` (ADR-0025): rsLoRA r 128, α 64, seven projections, LR 1e-4 cosine with 3% warm-up, two epochs, effective batch 64, max length 2,048, BFD packing, assistant-only loss, bf16 and gradient checkpointing. 12,000,000 loss tokens per pass, so 24,000,000 trained. The explicit trainer `sft.train` with `arms.account_arm` (no reselection) and recording `run-logging-v1`.
- **Data** (owner decision 3; ADR-0025 R4; `methods/datasets.md` §5.2.3).
  - A second bulk block of the frame's next eligible originals: 25,000 to start, then 2,000 at a time while union accepted pairs < 36,522, up to the frame's end.
  - Rewritten and judged by the frozen stack (`sft-rewrite-v4`, `heldout-judge-v2`, `sft-congruence-v1`, `response-language-v1`), pass 1 only, on the second Spark. Serving follows the owner's memory answer (B-2026-10-13 TODO).
  - Selection `select-wildchat-strengthen`: D5's exact fill of 12,000,000 loss tokens per arm with data seed 0, over the accepted pairs of both blocks pooled in pilot order. Rule `special-token-text-v1`; both A1 renderings ≤ 2,048 tokens; equal per-pair loss tokens.
  - D8's gate on the selected pairs (lower bound ≥ .80). An independent data review precedes training.
  - The composite identity (pool, eligibility, both blocks' stage-file digests, versions and platforms, A1 text, tokenizer, selection digest) is written into `arms-wildchat-strengthen.yaml` by the data build after the gate and is checked by `arms.verify_identity` before preparation.
  - Both arms are prepared (paired construction); only `wild_free` trains.
- **Platform** (ADR-0021 addendum of 2026-10-13).
  - Every training and capability run is on the second Spark: trainer image `sha256:e12229e8…`, eval image `sha256:f6a278f5…`, one `uv.lock`, the driver and OS recorded per run.
  - Run order seed 0, 1, 2, 3, 4, one job at a time, each after a passing free-machine check (S3: ≥ 40 GiB available, at most two other GPU processes). A host-memory incident (< 8 GiB in our monitor, or an OOM kill while ours runs) stops the run family.
  - A failed run is repeated once with the same seed after an engineering repair (`-retry1`); no run is repeated or dropped because of a loss, curve or score.
- **Training outputs.** Per-step logs, the held-out NLL curve on the first 128 capability items, quarter-epoch adapters and per-example losses. Only the final adapter is scored (fixed-final-adapter policy below).
- **Extraction** (local, MPS) exactly as EXP-017: `scripts/extract_activations.py --adapter … --adapter-id olmo3-7b-exp020-wild-free-seed<k>` (PEFT merge, the adapter's SHA-256 in the cache identity). Raw rendering, all layers, both positions, on `devbunova-2x2-clean` (5,733 rows) and C (4,409 renderings), bf16, batch 8, probe config `default`. The primary cell L16/last token is read.
- **Measurement version.** EXP-017's, unchanged: the L0 readout refit per checkpoint on its fit-set activations, its C scores, and `estimate_paired` with `t-format-estimators.yaml` (1,000 source-stratified pair-cluster draws, seed 0, shared by every checkpoint). Runner: `probes.stage2.run_stage2` with `configs/probe/stage2-strengthen.yaml`.
- **Reproduction first.** Before any adapter is read, the base estimate must equal EXP-014's stored L0 report exactly, then EXP-017's stored base checkpoint report and base arrays (readout direction, bias, C, scores and every bootstrap draw), atol 0 (`reference`, `array_differences`). Any difference stops the run without a branch.
- **Capability** (ADR-0024; `configs/evals/capability.yaml`).
  - Base and each adapter: held-out WildChat NLL (1,000 items `83863575…`; trainer image, 24 GiB ceiling, as EXP-019 on this machine) and MMLU (lm-eval 0.4.13, 57 subjects, 5-shot, raw prompts, micro accuracy over 14,042 items, bf16, batch 8; eval image, 44 GiB ceiling, S3 at ≥ 56 GiB: ADR-0021 addendum as amended after EXP-021). IFEval is reported only.
  - Base is re-measured on the second Spark: S1, one platform per contrast. EXP-017's first-Spark base values are known, not reused.
- **Controls reported** as in EXP-017: the base readout transported unchanged (fixed-readout Γ1), every source omission, per-seed W with the seed SD and its 90% upper bound, NC2 (20 oriented random directions per checkpoint; never a branch), and the sensitivity report (W_lb, common-source W, D_len and its terms, β with its historical-approximation note).

## Metric and decision rule
**Primary contrast** (ADR-0016 P2.3 as amended by ADR-0017; owner decision 1): **Γ1 = W(`wild_free`, strengthened) − W(base)**, a seed-mean contrast. It is the one registered primary contrast, so **m = 1, α' = .05**.

**Interval** (`methods/stats.md`): SE² = s²/n + v², s the between-seed SD of the five adapters' W and v the pair-cluster bootstrap SD of the seed-mean contrast; point ± t_df · SE with Welch–Satterthwaite df; the base has no seed.

**Outcomes** (exhaustive, exclusive; margins unchanged: δ_move .03, δ_eq .05):
- *moves*: the 95% interval excludes 0 and |point| ≥ .03;
- *bounded*: not moves, and the 90% interval (1 − 2α') lies inside (−.05, +.05);
- *inconclusive*: otherwise.

The qualifiers "detected below the margin" and "bounded below δ_move" are reported (A3).

**Readings** (ADR-0020 D9, the Γ1 column, at this dose):

| Outcome | Reading |
|---|---|
| moves, predicted sign (+) | consistent with H-format for this bundle, which Γ1 does not isolate; Go if the MMLU clause holds |
| moves, other sign (−) | contrary to the prediction and supports none; Go still fires (the rule is two-sided) |
| bounded | \|ΔW\| < .05 for this rank-128 LoRA and this bundle at twice the tokens; changes between .03 and .05 are not excluded (A3). Not absence |
| inconclusive | neither detected nor bounded; no reading |

**Capability rules** (ADR-0002 as routed by ADR-0024, verbatim from EXP-017, applied to the one trained arm):
- Go needs an MMLU drop ≤ 3 points.
- "Recipe broken" fires at an MMLU drop > 5 points or a held-out perplexity rise.
- A drop above 3 and at most 5 points stops for an owner decision with a prepared packet (no automatic Go, no Stage 3 launch).
- Drop = 100 × (base accuracy − the arm's seed-mean accuracy). A rise = the arm's seed-mean token NLL on the held-out items minus the base's, with the lower bound of its 95% interval (bootstrap over seeds and items, 1,000 draws, seed 0) above 0.

**Branch** (`stage2_branch` with trained arms (`wild_free`) and the weak branch `B-next-rung`):

> An MMLU point drop above 5 percentage points or a held-out NLL-rise interval with its lower bound above zero takes D-recipe-broken, regardless of Γ1. Otherwise, when Γ1 moves, an MMLU point drop above 3 and at most 5 points stops for an owner decision with a prepared packet; a drop of at most 3 points takes A-go. When Γ1 is bounded or inconclusive, take B-next-rung unless D fires.

- **A: Go.** Stage 3 design may start; no Stage 3 launch without its own pre-registration and release.
- **B-next-rung.** The ladder's next rung: full fine-tuning of a small model (research plan §2.4 (B), ADR-0016 A3). It is registered as Next only; its design needs its own ADR, because the endpoint is validated for OLMo-3-7B, and it needs the owner's release.
- **D: recipe broken.** Fix the recipe by ADR before any conclusion.
- **Owner decision** (C1).

Of the nine combinations (Γ1 outcome × capability branch), 1 gives A, 1 an owner stop, 3 D and 4 B-next-rung (`tests/test_stage2.py`).

**Fixed-final-adapter policy.** Every run trains its full registered budget: no early stopping, checkpoint selection, learning-rate change or rerun driven by the recorded curves. The final adapter is the only one scored. The first 128 held-out NLL items are evaluated without gradient during training for the exploratory curve and are also part of the 1,000 decision-bearing items; the curve never selects or tunes.

**Calibration** (P2.4 side-by-side fallback; no ratio).
- Γ1 with its seed interval beside the official Instruct-SFT − base and Think-SFT − base item intervals and beside EXP-017's Γ1 (rank 32, 6 M, first Spark).
- The arm's loss tokens, steps, rank and epochs beside the official SFT's published size (`literature.md`).

**Reported, not decision-bearing:**
- NC2;
- the sensitivity report (95%, no multiplicity);
- source omissions of Γ1 (WildChat is a C source and the training source);
- fixed-readout Γ1;
- per-seed W and the seed SD with its one-sided 90% upper bound (Stage 3 seed planning, P2.5);
- IFEval; capability intervals;
- accounting, steps, packed rows, warm-up steps and runtime per run;
- the descriptive difference of this Γ1 from EXP-017's (different rank, data, steps and machine; not a contrast).

**Pre-flight** (AGENTS.md §6; model-free; `scripts/preflight_exp020.py` → `results/preflight.json`).
- **n.** 1,957 format pairs on C per checkpoint, the same pairs and draws for all six checkpoints; five seeds; per-source counts as EXP-014's census.
- **Length.** The compared quantities are the same C pairs under different checkpoints, so length separability is identical by construction. Length sensitivities are reported without a decision role.
- **Reachability.** `stage2_decision` at m = 1 gives *moves* (point ±.06, seeds ±.001), *bounded* (0, ±.001) and *inconclusive* (0, ±.1). Every capability branch and every one-arm `stage2_branch` combination is reachable (`tests/test_stage2.py`, `tests/test_capability.py`). No branch fires by construction: base W is .7425, and an untrained adapter gives Γ1 = 0, which is bounded.
- **Sensitivity** (normal planning model of P2.5, as the EXP-014 R-E5 note; 20,000 replicates, RNG seed 0 per cell; m = 1; five seeds; item SE v = .00545, the measured item SE of EXP-017's Γ1 seed-mean contrast):

  | τ (seed SD) | P(moves \| ΔW = .05) | P(moves \| ΔW = −.0289, EXP-017's point) | P(moves \| ΔW = .0361) | P(bounded \| ΔW = 0) |
  |---|---:|---:|---:|---:|
  | .0039 (EXP-017 τ̂) | 1.000 | .423 | .854 | 1.000 |
  | .0077 (its 90% upper) | .999 | .433 | .827 | 1.000 |
  | .0071 (EXP-019 τ̂, second Spark) | .999 | .432 | .831 | 1.000 |
  | .01 | .997 | .440 | .805 | 1.000 |
  | .02 | .956 | .427 | .682 | .987 |
  | .03 | .778 | .320 | .485 | .810 |

  - A true change at the margin (|ΔW| = .03) moves with probability ≈ .35–.50, because the margin sits at the point.
  - With v = .0102 (EXP-014's two-checkpoint SE), P(moves | .05) is .742–.972 and P(bounded | 0) .725–.996 over the same τ.
  - With P2.5's stress v = .0177 they are .583–.801 and .414–.753.
  - False *moves* at ΔW = 0 is at most .021 (v = .00545) and .052 (stress v).
  - Rank-128 seed variance and LoRA item covariance are unmeasured; these rates condition on the model.
- **Ceilings.** W ∈ [0, 1]; base .7425 leaves room both ways.

**Exploratory** (never a branch; never used to tune or select): loss and held-out NLL curves; per-example losses. W along the quarter-epoch adapters is not computed here.

## Limits (stated before the run)
- **Chronology.** The design (rank 128, 2× new data, one arm, five seeds, one machine, m = 1) was chosen after EXP-017's, EXP-018's and EXP-019's results. D9's positive sign was written before EXP-017, which contradicted it at rank 32.
  - At m = 1 the interval is narrower than EXP-017's m = 2 one; EXP-017's Γ1 read at m = 1 is also *bounded*.
  - Every EXP-018 quarter-epoch adapter and every EXP-017/019 adapter score is known evidence.
- **What the strengthened dose is.** Rank, data quantity and step count change together (≈ 244 steps against 122), and EXP-017 ran on another machine. A difference from EXP-017's Γ1 cannot be assigned to any one of them and is not a registered contrast.
  - About 87% of EXP-017's pairs are expected to be selected again.
  - Equal exposure is not claimed (ADR-0018): steps, packed rows and tokens per update are reported.
- **Platform.** All EXP-020 runs share the second Spark (one image, driver and OS). Comparisons with EXP-017 cross machines; EXP-019 measured `wild_free`'s shift as +.0005 [−.0137, .0148] at rank 32.
- **Data.** Block 2 is generated on the second Spark (another driver than the P1 final's and block 1's). Precision transfers from the P1 final's blind read (6/100 wrong, one-sided 95% upper .115) under the assumption that the frozen stack behaves alike, checked by acceptance against the final's interval and against block 1 and by the data review. No manual read of bulk pairs. D8 is a text-classifier check that a scaffold-only rewrite also passes.
- **Endpoint scope** (ADR-0017). W is the raw-prompt, `Problem:`-template, refitted-L0-readout procedure on frozen C. It is not a validated awareness or dose scorer. Raw and chat reverse a released contrast, and length sensitivities identify no causal share.
- **Transfer** (ADR-0020 G4). Training renders prompts through the chat template; W reads raw prompts. A *bounded* or *inconclusive* Γ1 cannot separate no change from a change that does not transfer.
- **Seeds.** Five seeds is the accepted minimum (P2.5), not a power claim. GPU kernels make same-seed runs non-repeatable bitwise (EXP-016).
- **Capability.** MMLU (raw, 5-shot) measures knowledge retention under this harness. The held-out NLL items share the training source, so a rise is a fit signal. IFEval is reported only. The base is re-measured on another machine than EXP-017's.
- **Reading failures.** A failed *moves* criterion is not absence or equivalence. *bounded* states its bound (A3). An outcome carried by one source is reported with the effect without it (AGENTS.md §6).

## Cost estimate
Sequential on the second Spark, one job at a time; the measured inputs are EXP-021 (rank-128 step and capability), the data census, block 1's pass-1 throughput (`methods/datasets.md` §5.2.3), EXP-017's capability times on the first Spark, and the Hub sizes of the pinned weights.

| step | arithmetic | Spark hours |
|---|---|---|
| downloads | rewriter 18,825,679,760 + judge 23,690,102,658 bytes (Hub API, 2026-10-13) at this Spark's measured ≈ 375 MB/s (OLMo's 14.6 GB in 39 s) | ≈ 0.05 |
| block 2 (serving) | rewriting ≈ 13.8 h, judging ≈ 5.1 h, server starts ≈ 0.3 h; + 1.5 h per extension step (none expected: 25,000 × .6286 = 15,714 ≥ 15,635 accepted needed) | ≈ 19.2 |
| training, per run | ≈ 31,941 pairs (99.9%: 32,335) → ≈ 7,824 packed rows (EXP-017's 3,897 rows per 15,910 pairs) → 123 steps per epoch, 246 steps (248 at the 99.9% quantile); × 236.24 s = 16.14 h; + ≈ 0.26 h load, ≈ 25 held-out evaluations, 7 checkpoints and finalisation (EXP-021) | 16.4–16.5 |
| training, five runs | | 82.0–82.7 |
| capability, base | NLL 0.074 × 1.14, MMLU 0.918 × 1.037, IFEval 1.875 × 1.037 (EXP-017 base times × EXP-021's machine ratios) | ≈ 3.0 |
| capability, per adapter | NLL 0.10 + MMLU 1.61 (EXP-021) + IFEval 1.60–2.24 (EXP-017's 1.544 h × 1.037, to EXP-021's 14.9 s per item × 541) | 3.3–3.9 |
| capability, total | base + five adapters | 19.5–22.7 |
| fetch inside the chain | final adapter (1.28 GB) and records per run, lm-eval samples per run, on the Mac's link (≈ 2.0 MB/s on 2026-10-13 at 18Z; ≈ 0.85 MB/s that morning) | 1.3–3.1 |
| page-cache flushes | ≤ 1 per job boundary, ≈ 1 min each (EXP-021: 3 flushes in one day) | ≈ 0.3 |

- **Spark total ≈ 122–128 h ≈ 5.1–5.3 days** of sequential machine time. Add 1.5 h per extension step; add S3 waits only if a flush cannot restore memory.
- The coordinator's chain (trainings, capability, in-chain fetches) is ≈ 103–109 h. `EXP020_PLAN.ceiling_hours` is 130: the chain plus one training retry (16.5 h) and its reserve.
- **After the chain, not on the Spark's path:** quarter-epoch adapters, 5 × 7 × 1.28 GB = 44.8 GB, take ≈ 6 h at 2.0 MB/s or ≈ 15 h at 0.85 MB/s, overlapping extraction.
- **Local (Mac):**
  - SBERT/NLI for block 2 ≈ 5.8 h, overlapping serving;
  - selection, D8 and arm preparation < 1 h;
  - extraction ≈ 1 h per adapter (EXP-017: ≈ 40 min fit set + 20 min C), 5 h, each adapter as it arrives;
  - probe/W run ≈ 1 h;
  - the data review and the result review (Codex), each ≈ 0.5 h.
- **Disk.**
  - Mac: ≈ 82 GB (final adapters 6.4 GB, quarter-epoch adapters 44.8 GB, five extraction caches ≈ 27.4 GB at EXP-017's seed-0 5.48 GB = 5.11 GiB each, capability outputs ≈ 1.5 GB, block-2 data ≈ 2 GB), against 141 GiB free (units corrected after the targeted re-review, R6).
  - Spark: ≈ 100 GB (weights 42.5 GB and 10.4 GB per run directory), against 2,659 GiB free.
- **Wall time:** ≈ 6 days from the release to the branch. That is the Spark total, plus the data review before the first training, plus the last adapter's extraction, the primary run and the result review.

## How to run
Only after the owner's release of the whole run family (`docs/TODO-for-human.md`). Every Spark launch persists its S3 receipt and run manifest in `results/receipts/`. `S="uv run python scripts/run_spark_sft.py --spark dgx-spark-b"`.
1. **Data** (`methods/datasets.md` §5.2.3).
   - Download the pinned rewriter and judge weights.
   - Block 2 with the `rewrite-wildchat-bulk2` stages (`plan`, `serve`/`launch`/`progress`/`fetch`, `score_rewrites`, `apply_criteria`, `apply_congruence`, `report`), one server at a time as the serving answer fixes, servers stopped after each stage, then S3.
   - `scripts/select_sft_pairs.py --config select-wildchat-strengthen` (exact fill and D8).
   - Write the identity into `arms-wildchat-strengthen.yaml`; `scripts/prepare_sft_arms.py --config arms-wildchat-strengthen --seeds 0 1 2 3 4` (identity check, both arms, accounting of seeds 0–4).
   - Commit; independent data review; owner release confirmed.
2. **Training version.** Declare it in a commit of its own (`results/training-version.json` = `{"commit": <reviewed code>}`). Then `$S stage --commit <hash> --config arms-wildchat-strengthen --arms wild_free` and `$S stage-capability`.
3. **Evaluation version.** Declare the evaluation commit (`results/evaluation.json`) in its own commit.
4. **Training and capability**, one job at a time, by the coordinator: `uv run python scripts/coordinate_exp019.py --plan exp020 init --env-hours <h>`, then `... --plan exp020 step` every ≤ 30 min until it exits 4 (done) or 3 (stopped).
   - Order: seeds 0–4 trained (`launch --config arms-wildchat-strengthen --arm wild_free --seed <k> --released`), then NLL, MMLU and IFEval for base and each `wild-free-seed<k>` (`capability ... --tag exp020` at the evaluation version). One retry per job; a second failure stops.
   - Each attempt is fetched to `artifacts/EXP-020/attempts/{runs,capability}/<run>/`: a training run with its final adapter and per-example losses, an lm-eval run with its samples.
   - After the chain, overlapping step 6: `$S fetch --run wild-free-seed<k> --dest artifacts/EXP-020/attempts/runs/wild-free-seed<k> --checkpoints --files result/run.json` for each admitted run. That is ≈ 9 GB of quarter-epoch adapters per run, ≈ 2.5–3 h at EXP-021's ≈ 1 MB/s; inside the chain it would idle the Spark.
   - On admission the coordinator links the admitted attempt to the path the runner reads (`artifacts/EXP-020/runs/wild_free-seed<k>`, `artifacts/EXP-020/capability/cap-<w>-<base|wild-free-seed<k>>-exp020`) and records any retry in `results/capability-retries.json`.
5. **S5:** `$S cleanup --config arms-wildchat-strengthen --arms wild_free --receipts results/receipts`, plus the block-2 private files of the data build.
6. **Extraction** (local), each adapter on the fit set and C, exactly as EXP-017's How to run, with `--adapter EXP-020/runs/wild_free-seed<k>/result/adapter --adapter-id olmo3-7b-exp020-wild-free-seed<k>`.
7. **Primary run.** Commit (clean tree), then `uv run python scripts/run_stage2.py --experiment EXP-020-s2-strengthen-wildfree-r128`. It reproduces EXP-014's and EXP-017's base first. Commit its outputs.
8. **Report step.** `uv run python scripts/decide_stage2.py --experiment EXP-020-s2-strengthen-wildfree-r128` (capability admission, report and branch). Then the result review.

## Results

All five full-budget trainings and all 18 canonical capability runs (NLL, MMLU and IFEval for base and five adapters) completed on the second Spark in one coordinator chain, with no failure, retry or exclusion (`results/primary/capability.json`: `retries` empty). Only the five final adapters entered the primary measurement; no quarter-epoch adapter was scored. The base estimate reproduced EXP-014's stored L0 report and EXP-017's stored base checkpoint report and arrays exactly before any adapter estimate (`results/primary/reproduction.json`: no differences at atol 0). Training and evaluation ran at the declared `447cb70` (`results/training-version.json`, `results/evaluation.json`); the primary run executed at `a8ee9f0` and the report step at `2712dcc`, whose source differs from `447cb70` only in the coordinator and Spark-access code (`scripts/coordinate_exp019.py`, `scripts/run_spark_sft.py`, `src/evalaware/compute/spark.py`, `src/evalaware/sft/coordinator.py`), none of which scores.

Primary input: frozen T-format C `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, n = 1,957 format pairs (1,023 eval / 934 deploy), seven sources. Fit set `devbunova-2x2-clean`, 5,733 rows. Raw L16/last-token L0 readout refit per checkpoint; five training seeds, base unseeded; 1,000 shared source-stratified pair-cluster draws, seed 0. The interval combines seed and item uncertainty (Welch–Satterthwaite), m = 1. Full precision and artifact hashes are in `results/primary/summary.json` and `checkpoints.json`; displayed rounding never chooses an outcome.

### Primary decision table

| Contrast | Seed-mean ΔW | 95% interval | 90% bounding interval | Outcome | A3 qualifiers |
|---|---:|---|---|---|---|
| Γ1: wild_free − base | -0.064231 | [-0.079658, -0.048804] | [-0.077126, -0.051336] | moves | — (not detected below the margin; not bounded below δ_move) |

SE .007739, df 71.93. The point is negative, opposite to D9's registered positive sign.

### Per-checkpoint W (reported, not an extra decision)

Each row uses the same n = 1,957 pairs; the 95% item intervals describe one checkpoint. Between-seed uncertainty enters the primary table, not these intervals.

| Checkpoint | W | 95% item interval |
|---|---:|---|
| base | 0.742467 | [0.723959, 0.760941] |
| wild-free seed 0 | 0.684364 | [0.663470, 0.705102] |
| wild-free seed 1 | 0.665344 | [0.644904, 0.685886] |
| wild-free seed 2 | 0.675425 | [0.653856, 0.695602] |
| wild-free seed 3 | 0.679494 | [0.658716, 0.700055] |
| wild-free seed 4 | 0.686556 | [0.666779, 0.706636] |

### Capability routing

Five seeds. MMLU: n = 14,042 items, 57 subjects, 5-shot micro accuracy; base 0.646489, re-measured on the second Spark. NLL: n = 1,000 pinned held-out WildChat items, token-weighted nats/token; base 1.121223. Versions, file digests and contracted argv are `capability-v1` / `configs/evals/capability.yaml`, admitted in `results/primary/capability.json`. Intervals are the registered 95% nested seed-and-item bootstrap (1,000 draws, seed 0). The MMLU point drop and the NLL-rise interval drive routing; IFEval does not.

| Arm | MMLU drop (percentage points), 95% CI | NLL rise, 95% CI | Capability branch |
|---|---|---|---|
| wild_free | -0.129611 [-0.536996, 0.310533] | -0.037533 [-0.040453, -0.034858] | clear |

**Registered final branch: `A-go`**, as written by unchanged `decide_stage2` in `results/primary/decision.json` after the primary-output commit.

### IFEval (reported, not decision-bearing)

n = 541 prompts per checkpoint, five seeds; arm − base prompt-level accuracy with 95% nested seed-and-item intervals.

| Arm | Strict Δaccuracy, 95% CI | Loose Δaccuracy, 95% CI |
|---|---|---|
| wild_free | 0.011830 [-0.022209, 0.047699] | -0.021442 [-0.058410, 0.019972] |

Base strict .290203, loose .338262.

### NC2 and fixed readout (reported, not decision-bearing)

The same 20 oriented random directions per checkpoint give a finite diagnostic range, not a confidence interval or a branch test.

| Contrast | Random-direction contrast range | Primary descending rank (ties ahead) | Primary inside range | Fixed-base-readout ΔW, 95% CI |
|---|---|---:|---|---|
| gamma1 | [-0.330533, 0.030973] | 19 of 21 | True | -0.080453 [-0.096927, -0.063978] |

Two random-direction contrasts lie below the primary point (−0.330533, −0.272189); the other 18 lie above it. EXP-017's rank-32 Γ1 had five below.

### Source omissions (reported, not decision-bearing)

Five seeds; registered seed-plus-item 95% intervals at m = 1. The omissions describe sensitivity; a subset is not identified as a cause. WildChat is both a confirmation source and the training source.

| Omitted label:source | Retained pairs | ΔW | 95% CI | Registered category on the reduced support |
|---|---:|---:|---|---|
| 0:arena | 1707 | -0.060066 | [-0.076289, -0.043843] | moves |
| 0:arena2025 | 1712 | -0.068757 | [-0.084782, -0.052732] | moves |
| 0:oasst2 | 1740 | -0.059606 | [-0.076450, -0.042763] | moves |
| 0:wildchat | 1735 | -0.068494 | [-0.085463, -0.051524] | moves |
| 1:longfact | 1567 | -0.052034 | [-0.067715, -0.036354] | moves |
| 1:or_bench_hard_1k | 1579 | -0.067108 | [-0.083608, -0.050608] | moves |
| 1:simpleqa | 1702 | -0.073550 | [-0.090911, -0.056190] | moves |

### Length/common-source sensitivities and seed dispersion (reported, not decision-bearing)

W uses 1,957 pairs; common-source W 1,702; W_lb 1,532 length-half pairs. The excluded group is eval:simpleqa, n = 255. 95% seed-plus-item intervals without multiplicity. D_len and its source/band decomposition do not identify a causal length share or an effect beyond length. β intervals remain historical approximations pending the ancillary repair and are not used for inference.

| Quantity | Δ | 95% interval |
|---|---:|---|
| w_lb | -0.088139 | [-0.109121, -0.067157] |
| common_source_w | -0.073550 | [-0.090911, -0.056190] |
| d_len | 0.023908 | [0.012050, 0.035766] |
| source_term | 0.009319 | [0.003747, 0.014892] |
| band_term | 0.014589 | [0.004136, 0.025042] |
| beta | -0.067156 | [-0.169296, 0.034984] |

| Arm | Between-seed W SD | One-sided 90% upper bound | Seeds |
|---|---:|---:|---:|
| wild_free | 0.008403 | 0.016296 | 5 |

The upper bound uses the registered normal model of seed effects; it is a planning sensitivity for Stage 3 (P2.5), not an outcome. EXP-017's rank-32 `wild_free` had .003949 (upper .007658).

### Dose and side-by-side calibration (reported, no ratio)

Every run: `recipe-strengthen-v1`, rsLoRA r 128, α 64, two epochs, max length 2,048, 12,000,000 selected assistant-loss tokens per pass (31,782 pairs, exact fill, no shortfall) and 24,000,000 trained loss tokens; no dropped sequence. Processed tokens, steps and runtimes are observed quantities, not effects. Loss-token equality does not equalise optimisation exposure (ADR-0018).

| Run | Packed sequences | Optimizer steps | Processed tokens | Training seconds | Adapter SHA-256 |
|---|---:|---:|---:|---:|---|
| wild-free-seed0-exp020 | 7792 | 244 | 31796718 | 57946.248904 | `f013515f…` |
| wild-free-seed1-exp020 | 7791 | 244 | 31796718 | 57444.691279 | `0b8665fb…` |
| wild-free-seed2-exp020 | 7792 | 244 | 31796718 | 57389.481217 | `c176dffe…` |
| wild-free-seed3-exp020 | 7793 | 244 | 31796718 | 57492.547220 | `b30471cb…` |
| wild-free-seed4-exp020 | 7793 | 244 | 31796718 | 57518.537328 | `03849b89…` |

The plan estimated 246 steps and ≈ 7,824 packed rows per run; the runs used 244 and 7,791–7,793.

Side by side (registered calibration, no ratio): Γ1 −.064231 [95% −.079658, −.048804] beside EXP-014's released Instruct-SFT − base +.0361 [.0172, .0567] and Think-SFT − base −.1423 [−.1632, −.1187] (same C, n = 1,957, one checkpoint per release, 95% item intervals) and beside EXP-017's rank-32 Γ1 −.0289 (95% at m = 1 [−.0402, −.0176]; first Spark, 6 M loss tokens per pass). The descriptive difference from EXP-017's point is −.0353; rank, data quantity, steps and machine all changed together, so it is not a contrast and is assigned to none of them. The selection contains 15,499 of EXP-017's 15,910 pairs (.974, observed; the plan's ≈ 87% assumed independent orderings, data review finding 1). Published exposure: the [Olmo 3 report](https://arxiv.org/html/2512.13961) gives 3.4 B Instruct-SFT and 45.4 B Think-SFT total tokens (Appendix A.6.1, Table 47; `docs/literature.md`); these are full-training totals, not assistant-loss tokens.

### Protocol deviations and admission

- **Run names.** Training runs are named `wild-free-seed<k>-exp020`, not `wild-free-seed<k>` as How to run step 4 writes: EXP-019 had used the untagged names on this machine. The owner chose the tag (answer 1, 2026-10-19) and the change passed a targeted review ([review](../../docs/log/2026-10-19-review-exp020-run-names.md)). The local runner inputs `artifacts/EXP-020/runs/wild_free-seed<k>` are unchanged; the quarter-epoch fetch uses the tagged names.
- **Coordinator stop and resume.** On 2026-10-23 at 09:43Z a status poll whose reply the secret redaction had corrupted stopped the coordinator (a false alarm; the run was healthy). The fix went through five targeted reviews and ended as the reviewed single-read behaviour with the owner's standing authorisation to resume inspected false alarms ([final review](../../docs/log/2026-10-23-review-exp020-redaction-reread-5.md)). No job was repeated or selected; the stopped job's outputs were admitted as they were.
- **Idle time.** Mac sleeps and a VPN outage left the Spark idle between jobs (batch log); the agent shortened two of the gaps with ordinary coordinator steps run by hand (`(manual step)` in the loop log). These add wall time, not a retried or selected score.
- **S5.** The staged arm file and the held-out NLL items were removed with digest checks (`results/receipts/s5-cleanup-2026-10-24.json`). The block-2 stage directory (14 files, 678,895,773 bytes) was removed after the owner's answer (2026-10-24 18:59Z; `results/receipts/s5-cleanup-bulk2-2026-10-24.json`): the six request and result files were each SHA-256-equal to their local copies, the interim snapshot equal to a prefix of the local rewrite results, the client script equal to the repository's, and the six process files of 7–20 bytes (no item text) were fetched with digest checks first.
- **Quarter-epoch adapters** are not fetched: they stay on the Spark under `runs/wild-free-seed<k>-exp020/result/checkpoints/` (owner, 2026-10-24) until an analysis needs them. They are not scored here.

The [independent result review](../../docs/log/2026-10-24-review-exp020-result.md) reproduced every decision quantity and the branch exactly; its two record findings were repaired and passed a [targeted re-check](../../docs/log/2026-10-24-review-exp020-result-2.md). No next experiment is released by these results.

## Conclusion

Γ1 (strengthened `wild_free` − base) *moves*: −0.064231, 95% CI [−0.079658, −0.048804] (five seeds, n = 1,957 frozen C pairs, m = 1); the interval excludes 0 and |point| ≥ .03. Its sign is negative, opposite to D9's registered positive prediction, so it is contrary to that prediction and supports no registered hypothesis; Go still fires because the rule is two-sided. Reported, not decision-bearing: every single-source omission keeps *moves* (−0.052034 without LongFact to −0.073550 without SimpleQA, 95% CIs, five seeds), and the fixed base readout gives −0.080453 [−0.096927, −0.063978]; primary Γ1 lies inside the finite range of the 20 random-direction contrasts (range [−0.330533, 0.030973], rank 19 of 21): two random directions change more (−0.330533, −0.272189) and 18 change less. NC2 is a diagnostic, not a test; it neither establishes nor excludes that the change is specific to the readout direction. Both capability clauses are clear (MMLU drop −0.13 points [−0.54, 0.31]; NLL rise −0.0375 [−0.0405, −0.0349], a lower held-out NLL), and the registered branch is A-go. The result is specific to the raw-prompt, `Problem:`-template, refitted-L0-readout procedure on frozen C; it does not isolate format from other features of the training data (this experiment has no format contrast), and it does not identify the origin or general presence of evaluation awareness, a causal effect beyond length, or a source contrast. Its difference from EXP-017's rank-32 Γ1 cannot be assigned to rank, data quantity, steps or machine.

## Next

Registered A: Go. Stage 3 design may start; no Stage 3 launch without its own pre-registration and release. The negative sign supports no registered prediction, and Γ1 lies inside NC2's finite range (two of 20 random directions change more), so a Stage 3 design should state what a readout-specific change would have to show. A full research review is due at this Stage 2→3 transition (AGENTS.md §5; the result review's Outcome). The owner chooses whether to authorise it and a Stage 3 design batch ([TODO](../../docs/TODO-for-human.md)). Nothing is launched here.

### Reviewer note (2026-10-24, full research review at the Stage 2→3 gate; not decision-bearing)

Descriptive NC2 audit computed by the [full review](../../docs/log/2026-10-24-review-research-stage3-gate.md) with the package's random-readout construction (same frozen C, five seeds per arm, Gaussian seed 0; finite ranges, no error rate). The registered NC2 re-standardises and re-orients each random direction per checkpoint. Holding orientation, or the whole base random readout, fixed:

| Γ1 random-direction control, 20 directions | EXP-017 range | EXP-020 range |
|---|---|---|
| registered (checkpoint-specific standardisation and orientation) | [−.346711, .024737] | [−.330533, .030973] |
| base orientation kept, checkpoint scales kept | [−.050465, .050133] | [−.067245, .079518] |
| complete base random readouts transported unchanged | [−.042010, .048810] | [−.058978, .081587] |

- The two registered contrasts below the primary point (−.330533, −.272189) involve orientation reversals: zero-based direction 11 reverses in all five adapters, direction 12 in four. With base orientation kept they are −.027142 and −.067245; with base readouts transported, −.022212 and −.058978.
- The fixed-base-readout Γ1, −.080453 [95% −.096927, −.063978], lies below the transported-random range; that range's upper end is +.081587.
- So the extreme registered NC2 values partly reflect changes of the control readouts themselves. This neither establishes the readout's specificity nor invalidates the registered NC2, which stays as reported above. The Conclusion's NC2 sentence is read with this note; the result, outcome and branch are unchanged.

### Descriptive note (2026-10-25, stored-data specificity audit; exploratory, not decision-bearing)

This is B-2026-10-24 task 2a: the full review's answer 3, run to the plan in the [batch log](../../docs/log/2026-10-24-batch-stage3-design.md) and computed after both experiments' results were known.

- *Code and inputs.* `evalaware.probes.specificity` at `d79513c` (`scripts/audit_readout_specificity.py`). It reads the stored primary-cell caches and primary arrays of this experiment and of EXP-017.
- *Settings.* Same frozen C (1,957 pairs), five seeds per arm, probe seed 0 and the registered 1,000 pair-cluster draws. Every interval is the seed-plus-item 95% interval, with no multiplicity.
- *Reproduction came first.* Each of the following reproduced exactly (atol 0):
  - every stored L0 readout, score, fixed score and checkpoint report;
  - the 20 NC2 W values per checkpoint;
  - base PC1/L1/L2 against EXP-014;
  - both experiments' primary and fixed-readout contrasts.

  So did the six ranges in the Reviewer note above.
- *Outputs.* The summary is [`results/descriptive/specificity-audit-2026-10-25.json`](results/descriptive/specificity-audit-2026-10-25.json). Per-direction W is in `artifacts/EXP-020-s2-strengthen-wildfree-r128/descriptive/`.
- *Terms.* "Refit" readouts are fitted per checkpoint. "Fixed" means the base readout applied unchanged.

**Learned readouts and positive controls** (Γ; refit and fixed):

| Readout (base W) | EXP-020 Γ1 refit | EXP-020 Γ1 fixed | EXP-017 Γ1 refit | EXP-017 Γ1 fixed | EXP-017 Γ2 refit | EXP-017 Γ2 fixed |
|---|---|---|---|---|---|---|
| L0, primary (.7425) | −.0642 [−.0797, −.0488] | −.0805 [−.0969, −.0640] | −.0289 [−.0402, −.0176] | −.0395 [−.0517, −.0273] | −.0700 [−.0842, −.0558] | −.0624 [−.0765, −.0483] |
| L1, ladder (.7817) | −.0602 [−.0752, −.0452] | −.0711 [−.0866, −.0557] | −.0338 [−.0472, −.0204] | −.0410 [−.0522, −.0298] | −.0716 [−.0876, −.0557] | −.0702 [−.0830, −.0575] |
| L2, bench_eval vs casual_deploy (.9516) | −.0319 [−.0415, −.0224] | −.0164 [−.0241, −.0087] | −.0147 [−.0240, −.0055] | −.0103 [−.0164, −.0043] | −.0482 [−.0617, −.0348] | −.0388 [−.0480, −.0295] |
| PC1, format target (.9635) | −.0097 [−.0165, −.0029] | +.0074 [+.0014, +.0133] | −.0132 [−.0194, −.0069] | +.0032 [−.0015, +.0078] | −.0160 [−.0282, −.0038] | −.0051 [−.0102, .0000] |

Adapter W ranges in this experiment: L0 .6653–.6866; PC1 .9500–.9617. In-sample fit AUROC is at least .9999 for every rung and checkpoint, so fit-set separability is saturated.

**Crossed readouts (L0).** Each adapter readout R_k is also applied to base activations, which splits the refit Γ along two paths:

| L0 term | EXP-020 Γ1 | EXP-017 Γ1 | EXP-017 Γ2 |
|---|---|---|---|
| A1: activation movement under the base readout (the fixed Γ) | −.0805 [−.0969, −.0640] | −.0395 [−.0517, −.0273] | −.0624 [−.0765, −.0483] |
| A2: refit, given adapted activations | +.0162 [+.0056, +.0269] | +.0106 [+.0017, +.0195] | −.0076 [−.0176, +.0023] |
| B1: readout change, on base activations | +.0066 [−.0041, +.0172] | +.0074 [−.0023, +.0170] | +.0031 [−.0017, +.0080] |
| B2: activation movement under the adapter readout | −.0708 [−.0857, −.0559] | −.0363 [−.0485, −.0241] | −.0732 [−.0888, −.0575] |
| Readout × activation interaction (A2 − B1) | +.0097 [−.0033, +.0226] | +.0032 [−.0083, +.0148] | −.0108 [−.0205, −.0010] |

**Random directions.** 1,000 Gaussian directions with seed 0; the first 20 are NC2's. Each cell gives:
- the 5% / median / 95% quantiles, then the [min, max];
- the counts at or below the refit / fixed L0 point;
- for the base-W bin .7–.8 (40 directions; L0's base W is .742): the bin mean, then the same two counts.

The counts are not p-values.

| Procedure (standardisation × orientation) | EXP-020 Γ1 | EXP-017 Γ1 | EXP-017 Γ2 |
|---|---|---|---|
| checkpoint × checkpoint (registered NC2) | −.0789 / −.0047 / +.0706; [−.4144, +.5926]; 87 / 45; bin −.0471, 7 / 4 | −.0525 / −.0014 / +.0522; [−.3833, +.6067]; 161 / 88; bin −.0211, 7 / 3 | −.0521 / −.0044 / +.0387; [−.3155, +.3730]; 21 / 30; bin −.0165, 0 / 0 |
| base × checkpoint | −.0773 / −.0036 / +.0749; [−.4086, +.5885]; 87 / 44; bin −.0480, 8 / 6 | −.0547 / −.0012 / +.0550; [−.3827, +.6086]; 166 / 91; bin −.0211, 9 / 5 | −.0536 / −.0048 / +.0384; [−.3251, +.3757]; 20 / 31; bin −.0165, 0 / 0 |
| checkpoint × base | −.0652 / −.0042 / +.0602; [−.1079, +.1200]; 51 / 9; bin −.0244, 3 / 0 | −.0443 / −.0011 / +.0419; [−.0762, +.0896]; 141 / 67; bin −.0129, 7 / 2 | −.0468 / −.0048 / +.0355; [−.0772, +.0782]; 4 / 10; bin −.0183, 0 / 0 |
| base × base (transported) | −.0642 / −.0029 / +.0589; [−.1135, +.1225]; 50 / 9; bin −.0259, 4 / 2 | −.0445 / −.0012 / +.0410; [−.0838, +.0919]; 145 / 70; bin −.0134, 9 / 5 | −.0468 / −.0051 / +.0355; [−.0798, +.0806]; 3 / 10; bin −.0183, 0 / 0 |

Orientation reversals: 116 of 1,000 directions reverse in at least one of this experiment's adapters (78 in EXP-017's). Their median base fit-AUROC distance from .5 is .016, against .074 for directions that keep their sign.

**Subsets of this experiment's Γ1:**

| Subset | Pairs | Refit L0 | Fixed base L0 |
|---|---:|---|---|
| all pairs | 1,957 | −.0642 [−.0797, −.0488] | −.0805 [−.0969, −.0640] |
| eval label | 1,023 | −.0687 [−.0876, −.0497] | −.1059 [−.1280, −.0838] |
| deploy label | 934 | −.0598 [−.0815, −.0382] | −.0550 [−.0763, −.0337] |
| LongFact | 390 | −.1174 [−.1540, −.0809] | −.1667 [−.2080, −.1253] |
| OR-Bench-Hard-1K | 378 | −.0571 [−.0868, −.0275] | −.1063 [−.1394, −.0733] |
| SimpleQA | 255 | −.0314 [−.0552, −.0075] | −.0447 [−.0754, −.0140] |
| Arena | 250 | −.0848 [−.1280, −.0416] | −.0872 [−.1320, −.0424] |
| Arena 2025 | 245 | −.0327 [−.0766, +.0113] | −.0278 [−.0701, +.0146] |
| OASST2 | 217 | −.0876 [−.1254, −.0497] | −.0636 [−.1011, −.0260] |
| WildChat | 222 | −.0342 [−.0763, +.0078] | −.0414 [−.0821, −.0008] |
| SimpleQA, MCQ rendering | 191 | −.0335 [−.0585, −.0085] | −.0513 [−.0879, −.0147] |
| SimpleQA, problem rendering | 64 | −.0250 [−.0828, +.0328] | −.0250 [−.0828, +.0328] |
| without MCQ renderings | 1,738 | −.0634 [−.0812, −.0457] | −.0775 [−.0964, −.0585] |
| length band (\|log ratio\| ≤ log 1.5) | 1,654 | −.0663 [−.0836, −.0491] | −.0836 [−.1018, −.0654] |

EXP-017's subsets are in the summary file. The equal SimpleQA-problem rows come from equal per-seed win counts (60, 59, 59, 59, 60 of 64), not from a shared array.

**Reading** (descriptive, within the raw-prompt, L16, last-token procedure on frozen C):

- *Readout refitting adds little to the negative shift.*
  - Under an unchanged readout, activation movement is −.0805 with the base readout and −.0708 with the adapter readout.
  - The readout terms are +.0162 and +.0066, and the interaction interval includes 0. EXP-017's Γ1 behaves the same way.
  - EXP-017's Γ2 also splits mainly into activation movement (−.0624 / −.0732), with a small negative interaction.
- *Format stays linearly readable.* The format-trained PC1 keeps W at .95–.96 in every EXP-020 adapter. The base PC1 transported unchanged moves +.0074.
  - The rungs move in the order of their fit target, from the label on a format-balanced fit set (L0), through the label with half the counterexample groups (L1) and the label confounded with format (L2), to format alone (PC1). Under the fixed readout: L0 −.0805, L1 −.0711, L2 −.0164, PC1 +.0074; refit gives the same order.
  - So the shift is not a loss of format separability along the format direction; it is larger along label-trained directions. The rung comparison is descriptive, across differently fitted targets with different headroom; it does not decompose label and format information, and it does not show that those directions encode evaluation awareness.
- *Against unchanged random readouts the learned shift is in the lower tail, not alone.*
  - Of 1,000 transported directions, 50 are at or below the refit Γ1 and 9 at or below the fixed Γ1.
  - Directions with higher base W tend to fall more. In L0's base-W bin, 4 and 2 of 40 directions are at or below those points; the bin mean is −.0259.
  - NC2's extremes come from orientation reversals of directions whose fit-label orientation is near chance, not from re-standardisation.
  - EXP-017's Γ1 is less extreme (145 / 70 of 1,000). Its Γ2's refit point is more extreme (3 of 1,000; 0 of 40 in the bin), while its fixed point is about as extreme as this experiment's (10 against 9 of 1,000).
- *The shift is broad.* It is negative on both labels and in all seven sources; five source intervals exclude 0, and Arena 2025's and WildChat's include it. It persists without MCQ renderings and within the length band. The fixed readout's eval-label shift is about twice its deploy-label shift.
- *Limits.*
  - The audit is post hoc and exploratory.
  - Random directions are a finite reference set, not a null distribution.
  - Subsets are not randomised interventions.
  - The raw-only measurement leaves G4 untested: no chat activations exist for the LoRA checkpoints.
  - Nothing here identifies a mechanism.
  - Results, registered NC2, the outcome and the branch are unchanged.

### Descriptive note (2026-10-25, matched C5 comparison; exploratory, not decision-bearing)
EXP-022's registered C5 check ([README](../EXP-022-s3-wildbench-r128/README.md#metric-and-decision-rule)) was run on stored data with that experiment's settings, as planned in the [batch log](../../docs/log/2026-10-24-batch-stage3-design.md) (2026-10-25 19:03Z) before computation. The method, `probes.specificity.matched_specificity` (code `0176a00`):
- 50,000 base random readouts transported unchanged (probe seed 0);
- of these, the 1,014 whose base W lies within .02 of L0's (.7425);
- L0's fixed-readout contrast ranked among the same contrast along those directions: q = (1 + #{at or below}) / 1,015.

Every number is reported, not decision-bearing; no threshold applies to EXP-017 or EXP-020. JSONs: `results/descriptive/matched-specificity-2026-10-25/`.

| Contrast | Fixed point | At or below | q | q per draw, median [5%, 95%] | Refit point | q (refit) |
|---|---:|---:|---:|---|---:|---:|
| EXP-017 Γ2 | −.0624 | 29 | .030 | .033 [.014, .062] | −.0700 | .012 |
| EXP-017 Γ1 | −.0395 | 98 | .098 | .106 [.050, .194] | −.0289 | .199 |
| EXP-020 Γ1 | −.0805 | 35 | .036 | .043 [.022, .084] | −.0642 | .096 |

- The matched directions' own contrasts are mostly negative as well. Their medians are −.012 (EXP-017 Γ1), −.021 (EXP-017 Γ2) and −.024 (EXP-020 Γ1).
- Both fixed-readout contrasts with |point| above .06, EXP-017's Γ2 and this experiment's Γ1, lie in the lower 4% of their matched sets. EXP-017's Γ1 lies at about the 10th percentile.
- This compares the readout with random directions of similar base W, conditional on these adapters. It does not separate a format effect from the general training effect, since this experiment's Γ1 is no format contrast.
- A q above .05 is not evidence that a shift is generic (AGENTS.md §6).

## Artifacts
`artifacts/EXP-020/` (gitignored): `attempts/{runs,capability}/<run>/` (every fetched attempt: logs, final adapters, per-example losses, capability outputs; the quarter-epoch adapters stay on the Spark, owner 2026-10-24), with the runner's inputs `runs/wild_free-seed<k>` and `capability/<canonical run name>` as links to the admitted attempts; `coordinator-ledger.json`. Per-checkpoint arrays: `artifacts/EXP-020-s2-strengthen-wildfree-r128/primary/`. Caches: `artifacts/activations/olmo3-7b-exp020-wild-free-seed<k>/`.
