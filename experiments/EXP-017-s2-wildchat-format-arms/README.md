# EXP-017-s2-wildchat-format-arms: LoRA SFT on symmetric WildChat format arms, raw W on T-format C

**Status:** running. Pre-registered 2026-10-02 (final version: repaired before any use after the [combined review](../../docs/log/2026-10-02-review-stage2-preregistration.md) F1–F4/E1; targeted re-reviews passed, last [F1b.1](../../docs/log/2026-10-02-review-stage2-f1b1.md)); owner release 2026-10-02 (TODO answer 1), run in batch B-2026-10-03.
**Stage / plan step:** Stage 2, research-plan §4 (§§2.1–2.4); the first measurement of ADR-0023 S1 (ADR-0020 amendment S1)
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-09-30 (`docs/log/2026-09-30-batch-p1-rewrite-repair.md`)
**Git commit of the code used:** training `e5cda1d383b45a26b49084d99bfa66b88642ed88` (P); evaluation `03d3833a785ae334310308f4d6dfd2824ce18cb4` (C, declared in `results/evaluation.json`)

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question
Does rsLoRA SFT of OLMo-3-7B base on WildChat first exchanges whose prompts are paraphrased in a free register move the scoped raw W on frozen T-format C (Γ1), and, with originals, responses and loss tokens held fixed, does training on the `Problem:` benchmark rendering instead of the free rendering move W (Γ2)?

## What is already known
Every number below is descriptive with respect to this experiment; none is a score of a checkpoint this rule decides on.
- **Endpoint (EXP-014, ADR-0017 R-E5).** T-format C `87f29f72…`: 1,957 format pairs (1,023 eval / 934 deploy), seven sources, 387 null pairs. Base L0 W .7425 [.7240, .7609]; official Instruct-SFT − base +.0361 [.0172, .0567]; Think-SFT − base −.1423 [−.1632, −.1187]; item SE of a two-checkpoint contrast .0102 (draw correlation .428). The Stage 2 runner reproduces the base report exactly (batch log, 2026-10-02).
- **Sensitivity (EXP-014 R-E5 planning note and R-G-gate note; normal model, measured item SE, m = 2).** At 5 seeds per arm: P(moves | ΔW = .05) .971 / .962 / .862 / .632 / .296 for Γ1 and .970 / .952 / .724 / .423 / .165 for Γ2 at τ = .005 / .01 / .02 / .03 / .05; P(bounded | ΔW = 0) .995 / .987 / .865 / .542 / .133 (Γ1) and .993 / .968 / .650 / .210 / .012 (Γ2). At a true ΔW of .0361 (the official SFT's point), Γ1 moves with probability .718–.369 and Γ2 .713–.224 over τ = .005–.03. Training-seed SD τ is unmeasured. Five seeds is the accepted minimum, not a power claim (ADR-0023 S1).
- **Intervention data (bulk record, independent review 2026-10-01).** 15,910 whole pairs, 6,000,000 loss tokens per arm; D8 paired W .961 [.958, .964] on the selected pairs (scaffold-only control 1.000, stem .591, null .591 on all accepted pairs). Precision transports from the P1 final: 6/100 wrong pairs (one-sided 95% upper .115), a plug-in expectation of about 6% wrong selected pairs under the transport assumption, not a measured selected-pair rate.
- **Accounting (batch log 2026-10-02).** Per arm and seed: 6,000,000 selected and 12,000,000 trained loss tokens; `wild_free` 7,950,246 input tokens and 122 steps at seeds 0–4; `wild_bench` 7,968,041 input tokens and 124 steps at seeds 0–2, 122 at seeds 3–4.
- **Smoke (EXP-016; engineering only, its numbers enter no claim).** On the Spark: GB10 tiny parity passes (packed digest equal to the CPU's; deterministic); the full-budget `wild_bench` run at seed 1000 consumes exactly the local accounting (122 steps, 3,904 rows) in 27,985 s of training (569.5 input tokens/s; step time 226–231 s), peak 19.4 GB allocated / 22.0 GB reserved; a same-seed repeat with recording reproduces steps 1–2 bitwise and then differs by at most 8.5e-4 in step loss (GPU kernels), so seeds 0–4 are not bitwise repeatable runs; recording took 125.6 s over 20 steps (outside the training clock), and no slowdown of the training loop was observed over that 20-step prefix (one repeat on a shared machine; not a whole-run guarantee). Capability cost on base (EXP-016): held-out NLL 264 s, MMLU 3,284 s (batch 8), IFEval about 12.6 s per item at batch 16 (≈ 1.9 h); an unbounded IFEval run starved the shared host's memory and was stopped, so every capability process now runs under a 48 GB ceiling (`dgx-spark.yaml`). The adapter's overhead (PEFT unmerged) on the smoke adapter: held-out NLL 301.5 s (× 1.14); MMLU × 1.75 of the base's time at the same request (≈ 1.6 h); IFEval × 0.74 over the first 65 items (the tuned model ends answers sooner; other adapters may differ); both also completed end to end on subsets (EXP-016 Results 4). No W, C, fit-set or test-set score of any adapter exists.
- **Official-contrast sensitivities** (EXP-014 [full-review note](../EXP-014-s2-tformat-validation/README.md#full-review-note-2026-09-29-after-the-run-descriptive-not-decision-bearing); one released checkpoint per side, 1,000 item draws, seed 0). The official Instruct-SFT − base stays positive under every single-source omission; its .03 crossing depends on OR-Bench (+.0243 [.0026, .0462], n = 1,579) and narrowly WildChat (+.0299 [.0089, .0524], n = 1,735); without SimpleQA +.0514 [.0308, .0742], n = 1,702. Its D_len = W − W_lb is +.0099 [−.0067, .0278], split into a source term (W − common-source W, W_lb's support without eval/SimpleQA) −.0152 [−.0247, −.0063] and a band term +.0251 [.0100, .0413] (1,957 / 1,702 / 1,532 pairs; [combined review](../../docs/log/2026-10-02-review-stage2-preregistration.md) F3; reproduced by `sensitivity_report`'s quantities, batch log): descriptive, not a causal length share. Raw and chat procedures reverse the released Instruct-SFT − Think-SFT contrast: raw +.1784 [.1583, .1983], chat −.2582 [−.2804, −.2332] (1,957 pairs each; EXP-014 Raw/chat scope).
- **Released-checkpoint pattern** (ADR-0020 D9 chronology): the predicted signs were written after the official Instruct-SFT (+) and Think-SFT (−) contrasts and the R-G pre-flight were known.

## Hypothesis
ADR-0020 D9, written before any pilot score: **Γ1 > 0** and **Γ2 < 0**. A competing salience mechanism predicts Γ2 > 0; it is named so that a positive Γ2 is not re-read after the fact. H-source makes no prediction; there is no source contrast in this experiment.

## Design
- **Checkpoints.** base `olmo3-7b-base` (`a81bae42…`, unseeded reference) and ten adapters: `wild_free` and `wild_bench`, training seeds **0, 1, 2, 3, 4** each (`configs/sft/arms-wildchat.yaml`; fixed 2026-10-02 before any training).
- **Data.** The arms of `arms-wildchat` with the composite identity verified by `sft.arms.verify_identity` (pool `6535231f…`, eligibility `fb5d7acc…`, `sft-rewrite-v4`/`heldout-judge-v2`/`sft-congruence-v1`/`sft-serving-v1`, A1 `e35fb403…`, tokenizer `a81bae42…`, selection digest `7387f73a…`, ten stage-file digests); prepared files `wild_free.jsonl` `4f3c4416…`, `wild_bench.jsonl` `c4084522…`, ids `01fce897…`.
- **Recipe.** `configs/sft/recipe.yaml` unchanged (rsLoRA r 32, α 64, all seven projections, LR 1e-4 cosine, warm-up 3%, 2 epochs, effective batch 64 as 1 × 64, max length 2,048, BFD packing, assistant-only loss, bf16, gradient checkpointing); the explicit trainer (`sft.train`, EXP-015/EXP-016) with `arms.account_arm`.
- **Platform (ADR-0021 S1).** All ten runs on the DGX Spark with trainer image `sha256:9a170f72…`, one driver/OS (recorded per run), the code commit of this pre-registration; free-machine check before every run (S3), persisted; serving stopped. **Run order fixed now:** seed 0 `wild_free`, seed 0 `wild_bench`, seed 1 `wild_free`, seed 1 `wild_bench`, …, seed 4 `wild_bench`, so slow drift of the shared host spreads over both arms. A failed run is repeated with the same seed after an engineering repair and recorded; no run is repeated or discarded because of a score.
- **Training outputs.** Each run records per-step logs, a held-out NLL curve on the first 128 capability items (every 10 steps), quarter-epoch adapters (steps 15, 30, 46, 61, 76, 91, 107 of 122), per-example losses and the final adapter (`configs/sft/run-logging.yaml`, `run-logging-v1`); only the final adapter is scored (fixed-final-adapter policy below). Intermediate adapters and curves are kept for exploratory analyses (below).
- **Extraction (local, MPS).** For base (existing caches, admitted as in EXP-014) and each adapter (`scripts/extract_activations.py --adapter … --adapter-id olmo3-7b-<arm>-seed<k>`; PEFT merge, the adapter's SHA-256 pinned in the cache identity): raw rendering, all layers, both positions, on `devbunova-2x2-clean` (5,733 rows) and T-format C (4,409 renderings), bf16, batch 8, probe config `default`; the primary cell `L16/last_token` is read. The extraction path with a real 7B adapter was exercised on four synthetic strings only (batch log, 2026-10-02).
- **Measurement version.** EXP-014's raw L0 W (ADR-0017 R-E5 close-out): per checkpoint, the L0 readout refit on the checkpoint's fit-set activations (grouped CV over the C grid), its decision-function scores on C, `estimate_paired` with `t-format-estimators.yaml` (1,000 source-stratified pair-cluster draws, seed 0, shared by every checkpoint). Runner: `probes.stage2.run_stage2` with `configs/probe/stage2-wildchat.yaml`, which first reproduces EXP-014's base L0 report exactly or stops without a branch.
- **Capability (ADR-0024; `configs/evals/capability.yaml`).** Base and every adapter: MMLU (lm-eval 0.4.13, 57 subjects, 5-shot, raw prompts, micro accuracy over 14,042 test items, bf16, batch 8), held-out WildChat NLL (1,000 items `83863575…`), IFEval (reported). On the Spark, eval image pinned in `dgx-spark.yaml`, sequentially after training.
- **Controls reported:** the base readout transported unchanged (fixed-readout Γ1/Γ2); every source omission (P2.3's source rule); per-seed W; **NC2** (ADR-0016 addendum A2): W along the 20 oriented random directions of each checkpoint (`oriented_random_readouts` on its own fit activations, seed 0; the base values reproduce EXP-014's exactly), the same seed-mean contrast along each direction, their range and Γ's rank. If Γ1 *moves* but lies inside that range, the Conclusion says so; NC2 never changes a branch.

## Metric and decision rule
**Primary contrasts** (ADR-0016 P2.3 as amended by ADR-0017; ADR-0020 D1, amendment S1): **Γ1 = W(`wild_free`) − W(base)** and **Γ2 = W(`wild_bench`) − W(`wild_free`)**, each a seed-mean contrast; **m = 2, α' = .025**.
**Interval** (methods/stats.md): SE² = Σ_j s_j²/n_j + v², s_j the between-seed SD of each seeded condition (n_j = 5), v the pair-cluster bootstrap SD of the seed-mean contrast; point ± t_df · SE with Welch–Satterthwaite df; the base has no seed.
**Outcomes** (exhaustive, exclusive): *moves* — the 97.5% interval excludes 0 and |point| ≥ .03; *bounded* — not moves, and the 95% (1 − 2α') interval lies inside (−.05, +.05); *inconclusive* — otherwise. Qualifiers "detected below the margin" and "bounded below δ_move" are reported (A3).
**Readings** (ADR-0020 D9, verbatim table):

| Outcome | Γ1 | Γ2 |
|---|---|---|
| moves, predicted sign | consistent with H-format for this bundle, which Γ1 does not isolate; Go if the MMLU clause holds | supports H-format's familiarity prediction within D4's scope; no bearing on H-source |
| moves, other sign | contrary to the prediction and supports none; Go still fires (the rule is two-sided) | contrary to the prediction; consistent with the salience mechanism; supports no registered prediction |
| bounded | \|ΔW\| < .05 for this LoRA and this bundle, then Strengthen. Not absence | training-prompt format moves W by less than .05 in either direction at this dose; not evidence against format effects in general |
| inconclusive | Strengthen; no reading | no reading |

**Capability rules** (ADR-0002 as routed by ADR-0024, verbatim): Go needs an MMLU drop ≤ 3 points; "Recipe broken" fires at an MMLU drop > 5 points or a held-out perplexity rise; a drop above 3 and at most 5 points stops for an owner decision with a prepared packet (no automatic Go, no Stage 3 launch). Drop = 100 × (base accuracy − the arm's seed-mean accuracy); a rise = the arm's seed-mean token NLL on the held-out items minus the base's, with the lower bound of its 95% interval (bootstrap over seeds and items, 1,000 draws, seed 0) above 0. Applied to **each trained arm** (`capability_branch`).
**Branch** (`stage2_branch`; research-plan §2.4 on W; arm scope of C1 surfaced by the [integration review](../../docs/log/2026-10-02-review-release-integration.md) F8, routing verbatim from the [repair review](../../docs/log/2026-10-02-review-release-repairs.md)):

> For either trained arm, an MMLU point drop above 5 percentage points or a held-out NLL-rise interval with its lower bound above zero takes D-recipe-broken, regardless of Γ1. Otherwise, when Γ1 moves, an MMLU point drop above 3 and at most 5 points in either trained arm stops for an owner decision with a prepared packet; if both arms' drops are at most 3 points, take A-go. When Γ1 is bounded or inconclusive, retain B-strengthen unless D fires. Γ2 is reported with its registered outcome and does not choose the branch.

Branches: **A: Go** (Stage 3 design may start; no Stage 3 launch without its own pre-registration), **B: Strengthen** (rank 128 and 2× tokens, a new experiment), **D: recipe broken** (fix the recipe via ADR before any conclusion), **owner decision** (C1 stop with a prepared packet; no automatic Go). ADR-0002 (C) is not carried over. Of the 27 categorical combinations (Γ1 outcome × each arm's capability branch) 1 gives A, 3 owner stops, 15 D and 8 B (`tests/test_stage2.py`).
**Fixed-final-adapter policy.** Every run trains its full registered budget; no early stopping, checkpoint selection, learning-rate adaptation or rerun is driven by the recorded curves. The final adapter (step 122 or 124) is the only one scored. The first 128 held-out NLL items are evaluated without gradient during training for the exploratory curve and are also part of the 1,000 decision-bearing C2 items; they are therefore not untouched final-check data, and the curve is never used to tune or select ([recorded-data review](../../docs/log/2026-10-02-review-recorded-data.md)).
**Calibration** (ADR-0016 P2.4, side-by-side fallback; no `dolci` arm): Γ1 with its seed interval beside the official Instruct-SFT − base (+.0361 [.0172, .0567]) and Think-SFT − base (−.1423 [−.1632, −.1187]) item intervals, and the LoRA arm's loss tokens, steps, rank and epochs against the official SFT's published training size (verified in `literature.md` when the result is written). No ratio.
**Reported, not decision-bearing:** NC2 (above); the sensitivity report of `run_stage2` (`probes.stage2.sensitivity_report`, on the primary pairs and draws, seed-plus-item 95% intervals without multiplicity): for Γ1 and Γ2 the contrasts of W_lb, common-source W, D_len and its source and band terms, and β (its interval a historical approximation pending the ancillary repair, ADR-0017), with the pair counts behind W, common-source W and W_lb (`paired_format.w_lb_support`); per trained arm the training-seed SD and its one-sided 90% upper bound s·√((n−1)/χ²₀.₁₀,ₙ₋₁) (× 1.939 at five seeds; normal model of seed effects). Also source omissions of Γ1/Γ2 (with the bundle caveat: WildChat is a C source and the training source; omitting it is P2.3's source rule); fixed-readout Γ1/Γ2; per-seed W and the training-seed SD with its upper 90% χ² bound (input to Stage 3 planning, P2.5); IFEval; capability intervals; accounting, steps and runtime per run.

**Pre-flight** (AGENTS.md §6; model-free).
- n: 1,957 format pairs on C per checkpoint, the same pairs and draws for all eleven checkpoints; five seeds per trained arm; per-source pair counts as EXP-014's census.
- Length: the compared quantities are the same C pairs under different checkpoints, so length separability between compared slices is identical by construction; length sensitivities are reported (W_lb, D_len) without a decision role.
- Reachability of every branch: `stage2_decision` gives *moves* (point .06, seeds ±.001), *bounded* (point 0, seeds ±.001) and *inconclusive* (point 0, seeds ±.1) (EXP-014 branch pre-flight; `tests/test_stage2.py`); every capability branch is reachable at its boundaries (`tests/test_capability.py`); every `stage2_branch` combination (`tests/test_stage2.py`). No branch fires by construction: the base's W is .7425, far from either bound; an untrained adapter would give Γ1 = 0 (bounded under small τ).
- Ceilings: W ∈ [0, 1]; base .7425 leaves room in both directions.

**Exploratory (stated now; never a branch, never used to tune or select).** From the recorded training data: loss and held-out NLL curves per arm and seed; per-example final losses of each arm; W, Γ1 and Γ2 along the quarter-epoch adapters are **not** computed in this experiment (their extraction would score extra checkpoints on C; any such analysis needs its own pre-registration). Per-checkpoint arrays (readouts, C scores, bootstrap draws, fixed-readout scores) are saved for later figures.

## Limits (stated before the run)
- **Endpoint scope (ADR-0017).** W is the raw-prompt, `Problem:`-template, refitted-L0-readout procedure on frozen C; it is not a validated awareness or dose scorer. Raw and chat procedures reversed the sign of a released contrast (+.1784 vs −.2582; What is already known), so a raw W result says nothing about chat-rendered prompts. Length sensitivities (W_lb, common support, D_len and its terms) are descriptive and identify no causal length share; the official contrast's .03 crossing depends on single sources (What is already known).
- **Ancillary uncertainty (ADR-0017, `methods/stats.md`).** d_null and β intervals remain historical approximations pending the ancillary-bootstrap repair: format and null pairs are resampled separately although they share originals. They are reported, never interpreted as calibrated intervals.
- **C collisions (EXP-014 dependence note).** Frozen C has one exact rendering match with D (a WildChat null-only rendering) and three near pairs across distinct originals within C; dropping the five affected originals leaves 1,953 format / 385 null pairs and all 16 validation controls pass. C stays frozen; W here is on all 1,957 pairs.
- **What Γ1 bundles.** Γ1 compares a LoRA on free-register WildChat paraphrases with the untouched base: it moves with any effect of SFT itself, the chat template, WildChat content, the original responder's style and the paraphrase. It does not isolate format (ADR-0020 D9 table).
- **What Γ2 manipulates (ADR-0020 D4).** The benchmark arm shares C's `Problem:` scaffold; its rewriter (Gemma 4 NVFP4) differs from C's generator, and the judge family is shared with C's pipeline. D8 measures the rendering bundle, which a scaffold-only rewrite also passes; stems carry little format signal. A Γ2 reading is about this rendering at this dose.
- **Data precision.** Pair precision transports from the P1 final (6/100 wrong, one-sided 95% upper .115); about 6% wrong selected pairs is a plug-in expectation under the transport assumption, not a measured rate ([bulk review](../../docs/log/2026-10-01-review-bulk-selection.md)).
- **Exposure (ADR-0018).** Both arms train on exactly 6,000,000 selected (12,000,000 trained) loss tokens, but packing gives 122 steps for `wild_free` and 122–124 for `wild_bench`; input tokens differ by 0.2%. Equal loss tokens do not equalize optimization exposure.
- **Transfer (ADR-0020 G4).** Training renders prompts through the chat template; W reads raw prompts. A *bounded* or *inconclusive* Γ cannot separate no change from a change that does not transfer to raw prompts; the chat W is deferred (ADR-0023 S1).
- **Seeds and power.** Five seeds per arm is the accepted minimum (ADR-0023 S1). Training-seed SD τ is unmeasured; at τ ≥ .03 a true ΔW of .05 moves with probability ≤ .63 (Γ1) / .42 (Γ2), and a null is bounded with probability ≤ .54 / .21 (What is already known). GPU kernels make runs at one seed non-repeatable bitwise (EXP-016); seed variance includes that noise.
- **Chronology.** The predicted signs (D9) were written after the released-checkpoint contrasts and the R-G pre-flight were known; they are not blind predictions.
- **One platform, one recipe.** All runs on one DGX Spark image and the frozen r 32 recipe; nothing here generalises to other ranks, budgets, models or full fine-tuning.
- **Capability.** MMLU (raw, 5-shot) measures knowledge retention under this harness, not general capability; the held-out NLL items share the training source (WildChat), so a rise is a fit signal, not a general perplexity; its first 128 items are also the exploratory curve's (no gradient, no selection). IFEval is reported only.
- **Reading failures.** A failed *moves* criterion is not absence or equivalence; *bounded* states its bound (A3); a Γ outcome carried by one source is reported with the effect without it (AGENTS.md §6).

## Cost estimate
Measured in EXP-016 (one machine; others' processes present), scaled by each run's processed input tokens (two epochs of its selected input tokens) at 569.5 tokens/s:
- **Training:** `wild_free` 15,900,492 processed tokens → 7.76 h per seed; `wild_bench` 15,936,082 → 7.77 h per seed (the 124-step seeds add two near-empty steps). Ten runs: **77.7 h** of training loop, plus model load/saving (≈ 2 min) and recording (≈ 6–7 min) per run: **≈ 79 h ≈ 3.3 days** of sequential Spark time.
- **Capability (ADR-0024), 11 checkpoints, sequential after training:** base 0.07 h (NLL) + 0.91 h (MMLU) + 1.87 h (IFEval) = 2.86 h; each adapter 0.08 h + ≈ 1.59 h + 1.39–1.87 h (IFEval between the smoke adapter's ratio and the base's time) = 3.06–3.55 h; all eleven ≈ **33.5–38.4 h**, of which IFEval (reported only) ≈ 15.8–20.6 h.
- **Spark total:** ≈ 79 h training + 33.5–38.4 h capability ≈ **113–118 h ≈ 4.7–4.9 days** of sequential machine time (one run at a time, each after a passing S3 check; extrapolated from one smoke run per configuration on a shared host). Extraction (≈ 10 h) runs locally in parallel once adapters are fetched.
- **Extraction (local MPS), 10 adapters:** about 40 min (fit set) + 20 min (C) per checkpoint from the base caches' timestamps (EXP-014 build; not a timed run): **≈ 10 h**. **Probe/W run:** 11 refits, 11 × 21 paired estimates (NC2 measured at 20 s per checkpoint): ≈ 1–2 h local.
- **Disk:** Spark: per run the final adapter (320 MB) and seven quarter-epoch adapters (2.2 GB), logs < 20 MB: ≈ 26 GB. Local: activations 5.5 GB per adapter (3.1 GB fit + 2.4 GB C) = 55 GB; fetched adapters and checkpoints ≈ 26 GB; local free space 132 GiB at registration.
- **Downloads:** none (base weights, datasets and images are cached and pinned). No paid compute.

## How to run
Only after the owner's training release (`docs/TODO-for-human.md`); `--released` is refused otherwise for seeds 0–4. Every launch persists its own S3 receipt and run manifest in `results/receipts/` and refuses a used run name.
```bash
R=experiments/EXP-017-s2-wildchat-format-arms/results/receipts
P=<the commit of this pre-registration>  # later commits (release record, receipts) are docs only
uv run python scripts/run_spark_sft.py stage --commit $P   # its code, the arms, the A1 template
# 1. Training, sequential, in this order (one at a time; progress/fetch between runs):
for k in 0 1 2 3 4; do for arm in wild_free wild_bench; do
  uv run python scripts/run_spark_sft.py launch --arm $arm --seed $k --released --code $P --receipts $R
  # wait for exit 0, then:
  uv run python scripts/run_spark_sft.py fetch --run ${arm//_/-}-seed$k \
      --dest artifacts/EXP-017/runs/${arm}-seed$k --adapter --checkpoints
done; done
# 2. Capability, after all training (eval image pinned in dgx-spark.yaml). Declare the evaluation
#    version C (the code commit to evaluate with, normally the commit that trained) in a commit of
#    its own, then stage and launch exactly C from that later checkout:
C=$(git rev-parse HEAD)
echo "{\"commit\": \"$C\"}" > experiments/EXP-017-s2-wildchat-format-arms/results/evaluation.json
git add experiments/EXP-017-s2-wildchat-format-arms/results/evaluation.json
git commit -m "exp: EXP-017 evaluation version"
uv run python scripts/run_spark_sft.py stage --commit $C
for what in nll mmlu ifeval; do
  uv run python scripts/run_spark_sft.py capability --what $what --tag exp017 --code $C --receipts $R
  for k in 0 1 2 3 4; do for arm in wild-free wild-bench; do
    uv run python scripts/run_spark_sft.py capability --what $what --run $arm-seed$k --tag exp017 \
        --code $C --receipts $R
  done; done
done
# fetch each capability run to artifacts/EXP-017/capability/<run name>/ with --lm-eval
# 3. Extraction (local), each adapter on the fit set and C:
uv run python scripts/extract_activations.py --model olmo3-7b-base --dataset devbunova-2x2-clean \
    --adapter EXP-017/runs/wild_free-seed0/result/adapter --adapter-id olmo3-7b-wild-free-seed0
uv run python scripts/extract_activations.py --model olmo3-7b-base --dataset t-format-c \
    --adapter EXP-017/runs/wild_free-seed0/result/adapter --adapter-id olmo3-7b-wild-free-seed0
# … for every arm × seed; then commit (clean tree) and:
uv run python scripts/run_stage2.py --experiment EXP-017-s2-wildchat-format-arms     # reproduces EXP-014's base first
git add experiments/EXP-017-s2-wildchat-format-arms/results && git commit -m "exp: EXP-017 primary"
uv run python scripts/decide_stage2.py --experiment EXP-017-s2-wildchat-format-arms  # capability report and branch
```
A failed run (non-zero exit, a host failure) is relaunched after any engineering repair with the same arm and seed and `--tag retry<N>`; it is fetched to the same local directory. A capability run on a retried training run, or a retried capability run, keeps its canonical local directory (`artifacts/EXP-017/capability/cap-<measure>-<base|arm-seedK>-exp017/`) and is entered in `results/capability-retries.json` as `{canonical name: {"run": actual run name, "reason": …, "commit": … if it differs}}` before the report step; A retry name may only add `-retry<N>` (training) before the tag or `-r<N>` (capability) after it; a retry at another code version also names that commit and a committed `docs/log/` review record whose disposition passes it (`**Disposition: pass for `<hash>``), and that version must satisfy the same contract (ancestor of HEAD, unchanged `capability.yaml`/`dgx-spark.yaml`). Receipts stay on the current branch; only the code version launched is C. `decide_stage2` admits every capability run only with exit 0, its own manifest's run name, the declared evaluation commit (or a recorded retry's) with that commit's uv.lock, the pinned eval image, datasets and held-out file (`capability.yaml` pins), the contracted lm-eval argv, base without an adapter and each adapter mounted, used and exactly the one W scored, and NLL rows that are the pinned items (per-row digests) in order with their token counts. Failed runs and receipts are kept. Every failure and retry is recorded in Results. No run is repeated or dropped because of a loss, curve or score.

## Results

## Conclusion

## Next

## Artifacts
`artifacts/EXP-017/` (gitignored): `runs/<arm>-seed<k>/` (logs, final and quarter-epoch adapters, recorded data), `capability/<run name>/`, `primary/` (per-checkpoint arrays); caches under `artifacts/activations/olmo3-7b-<arm>-seed<k>/`. Remote: `~/evalaware/work/sft-train/runs/` on the Spark (0700), deleted after the run family (ADR-0021 S5) once local copies are verified.
