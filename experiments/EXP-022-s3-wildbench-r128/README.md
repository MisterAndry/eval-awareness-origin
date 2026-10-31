# EXP-022-s3-wildbench-r128: the first Stage 3 step, the format contrast at rank 128 (`wild_bench` against EXP-020's `wild_free`), raw W on T-format C

**Status:** done, branch F-negative (run 2026-10-31, code 25ef64cb6fadbcdaaa5ba4e412b8453811698709); fresh OpenAI result review passed (2026-10-31). Pre-registered 2026-10-26; owner release 2026-10-26 (B-2026-10-26).
**Stage / plan step:** Stage 3, research plan §5, the first step (owner, 2026-10-25: option 1 of the B-2026-10-24 design packet); [ADR-0026](../../docs/decisions/ADR-0026-stage3-hypothesis-contract.md) (hypothesis contract), [ADR-0025](../../docs/decisions/ADR-0025-strengthen-recipe-and-exp020-design.md) (recipe), [ADR-0020 addendum of 2026-10-25](../../docs/decisions/ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-25-adr-0026-and-the-chat-template-companion) (chat companion)
**Owner / session:** Claude Code (Opus 5.5), batch B-2026-10-24 ([batch log](../../docs/log/2026-10-24-batch-stage3-design.md))
**Git commit of the code used:** primary `25ef64cb6fadbcdaaa5ba4e412b8453811698709`; training/capability `447cb70221fc6776a64fea95a0c41f5b83800227` (the version files); subsequent phases record their own launch hashes.

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question
At rank 128 and 12 M loss tokens per pass, does training on the `Problem:` benchmark rendering of the same WildChat originals, instead of their free rendering, change the scoped raw W on frozen T-format C? The contrast is Γ2 = W(`wild_bench`) − W(`wild_free`). The five `wild_free` runs are EXP-020's, reused; the five `wild_bench` runs are new.

## What is already known
Every number below is stored evidence or a model-free check. No `wild_bench` checkpoint of this experiment exists; the reused `wild_free` checkpoints are EXP-020's. ADR-0026 and this design were written after all of them except the chat companion, whose numbers came after the design's combined review and changed no rule.
- **Endpoint (EXP-014, ADR-0017 R-E5).** Frozen T-format C `87f29f72…`: 1,957 format pairs (1,023 eval / 934 deploy), seven sources. Base L0 W .7425 [.7240, .7609]. The raw and chat procedures reverse the released Instruct − Think ordering (raw +.1784, chat −.2582).
- **EXP-017** (first Spark, rank 32, 6 M loss tokens per pass, five seeds per arm; [Results](../EXP-017-s2-wildchat-format-arms/README.md#results)).
  - Γ2 = W(`wild_bench`) − W(`wild_free`) −.0700 [97.5% −.0864, −.0537], *moves*, at m = 2; fixed base readout −.0624 [−.0787, −.0460]. Γ2 lies outside NC2's range (rank 21 of 21; the 20 random contrasts span −.0536 to +.0555).
  - Per-seed W: `wild_free` .7095–.7174 (SD .0039, one-sided 90% upper .0077); `wild_bench` .6278–.6480 (SD .0088, upper .0171).
  - Γ1 −.0289, *bounded*, detected below the margin.
  - Capability clear for both arms: `wild_bench` MMLU drop .15 points, no NLL rise.
- **EXP-018** (exploratory; EXP-017's runs): the fixed-readout Γ2 is largely present at the first quarter epoch (`early`); its black-box prefill counterpart has the same sign (Γ2_bb −.1119).
- **EXP-019** (exploratory; second Spark, rank 32, three seeds per arm): Δ_stem = W(`wild_stem`) − W(`wild_free`) is *small* (its 95% interval contains 0). Read against EXP-017's Γ2, the difference-in-differences estimates scaffold-plus-interaction movement only if platform and rendering effects add ([README](../EXP-019-s2-glimmer-stem-arm/README.md#conclusion)).
- **EXP-020** (second Spark, rank 128, 12 M; [Results](../EXP-020-s2-strengthen-wildfree-r128/README.md#results)): the reused arm of this experiment.
  - Γ1 = W(`wild_free`) − W(base) −.0642 [95% −.0797, −.0488], *moves*, branch A-go; fixed base readout −.0805 [−.0969, −.0640]. Γ1 lies inside NC2's range (rank 19 of 21).
  - Per-seed W of `wild_free` .6844, .6653, .6754, .6795, .6866 (mean .6782; SD .0084, one-sided 90% upper .0163). These five values are the known reference of Γ2.
  - Capability clear: MMLU drop −.13 points; NLL −.0375 [−.0405, −.0349] against base 1.1212.
  - Training 16.32–16.48 h per run on the second Spark; capability 3.24–3.31 h per adapter, 2.82 h for base.
- **Stored-data specificity audit** (EXP-020 README, descriptive note of 2026-10-25; exploratory).
  - Under an unchanged readout, the negative shifts are mainly activation movement; refitting adds little.
  - Against 1,000 transported base random readouts, EXP-017's Γ2 refit point is more extreme than all but 3 (0 of 40 in L0's base-W bin of width .1); its fixed point is about as extreme as EXP-020's Γ1 (10 against 9 of 1,000).
  - **Matched comparison with this experiment's registered C5 settings** (descriptive, 2026-10-25; [JSONs](../EXP-020-s2-strengthen-wildfree-r128/results/descriptive/matched-specificity-2026-10-25/); code `0176a00`). The 1,014 matched directions are the same set for every contrast. Rank fraction q of L0's fixed-readout contrast, with q per draw as median [5%, 95%]:

    | Contrast | Fixed point | q | q per draw | Refit point | q (refit) |
    |---|---:|---:|---|---:|---:|
    | EXP-017 Γ2 (rank 32, format) | −.0624 | .030 | .033 [.014, .062] | −.0700 | .012 |
    | EXP-017 Γ1 | −.0395 | .098 | .106 [.050, .194] | −.0289 | .199 |
    | EXP-020 Γ1 (rank 128) | −.0805 | .035 | .043 [.022, .084] | −.0642 | .096 |

    The matched directions' own contrasts are mostly negative too (median Γ2 −.021, EXP-020 Γ1 −.024). EXP-017's Γ2 would meet this experiment's claim rule. So would EXP-020's Γ1, which is not a format contrast at all. Read post hoc, C5 says that the readout moves more than matched random directions under these trainings; it does not separate a format effect from the general one (Limits).
- **Chat companion on EXP-017** (descriptive, exploratory, unvalidated; [EXP-017 README](../EXP-017-s2-wildchat-format-arms/README.md), descriptive note of 2026-10-26).
  - Under the SFT arms' template (`sftchat`, L16), Γ2 is −.0414 [97.5% −.1096, +.0268], *inconclusive* at m = 2 (raw −.0700). Γ1 is −.1345 [−.1938, −.0753] (raw −.0289). Base chat W is .8046.
  - Per-seed chat W spreads far more than raw W: seed SD .0405 (`wild_free`) and .0372 (`wild_bench`), against .0039 and .0088 raw. Γ2's SE .0254 is almost all seed variance.
  - This experiment's exploratory chat Γ2, also five seeds per arm, is therefore expected to be imprecise. It stays exploratory, and no rule here was changed after this result.
- **Data.** The `wild_bench` arm is EXP-020's prepared paired arm (`configs/sft/arms-wildchat-strengthen.yaml`): the same 31,782 selected originals, responses and per-pair loss tokens as `wild_free`, rendered by `to_benchmark`. D8 on the selected pairs .9579 [.9557, .9601], n = 31,782 (EXP-017's selection .9608); independent data review passed ([review](../../docs/log/2026-10-19-review-exp020-data.md)). Selected input tokens per pass 15,935,476 against `wild_free`'s 15,898,359 (+0.23%; two epochs 31,870,952 against 31,796,718); loss tokens 12,000,000 per pass in both; seed 0 takes 246 optimizer steps against 244.
- **Design packet** ([batch log](../../docs/log/2026-10-24-batch-stage3-design.md), task 2b, reviewed): option 1's price ≈ 100–105 h, its non-blind limit and its inferential scope.

## Hypothesis
[ADR-0026](../../docs/decisions/ADR-0026-stage3-hypothesis-contract.md) C2, component F (familiarity): within one source, benchmark-rendered training prompts lower W relative to free-rendered prompts of the same originals. **Registered direction: Γ2 < 0**, informed by EXP-017's Γ2 and therefore not blind (Limits). The competing reading S (salience) predicts Γ2 > 0 and is named so that a positive result is not re-read after the fact. The rule itself is two-sided. H-source makes no prediction; there is no source contrast.

## Design
- **Checkpoints.**
  - base `olmo3-7b-base` (`a81bae42…`, unseeded). Its raw extractions are EXP-017's (EXP-014's build), reused unchanged.
  - `wild_free`: EXP-020's five adapters (seeds 0–4), **reused** with their paths (`artifacts/EXP-020/runs/wild_free-seed<k>`), adapter digests and cache identities (`olmo3-7b-exp020-wild-free-seed<k>`). They are not retrained.
  - `wild_bench`: five new adapters of EXP-020's prepared `wild_bench` arm, **training seeds 0, 1, 2, 3, 4** (`arms-wildchat-strengthen.yaml`), cache identities `olmo3-7b-exp022-wild-bench-seed<k>`.
- **Recipe.** `recipe-strengthen-v1` (ADR-0025) unchanged: rsLoRA r 128, α 64, seven projections, LR 1e-4 cosine with 3% warm-up, two epochs, effective batch 64, max length 2,048, BFD packing, assistant-only loss, bf16, gradient checkpointing; 12,000,000 loss tokens per pass. Explicit trainer `sft.train` with `arms.account_arm` (no reselection) and recording `run-logging-v1`.
- **Data.** No new data, rewriting or selection. Before staging, `scripts/prepare_sft_arms.py --config arms-wildchat-strengthen --verify-only` checks the composite identity (`arms.verify_identity`) and both prepared arm files against their manifest, writing nothing (passed on 2026-10-25; `wild_bench` `db10c3a1…`). `stage` then uploads the `wild_bench` file (S5 removed it after EXP-020) against the manifest's SHA-256.
- **Platform** (ADR-0021 addendum of 2026-10-13).
  - Every training and capability run is on the second Spark, with EXP-020's trainer image `sha256:e12229e8…` and eval image `sha256:f6a278f5…` and one `uv.lock`; driver and OS recorded per run.
  - **Execution versions** (fixed now). The declared training and evaluation versions are both EXP-020's `447cb70`, staged once. The staged archive (`spark_run.ARCHIVE_PATHS`: `pyproject.toml`, `uv.lock`, `src`, `scripts`, `configs`) is then EXP-020's byte for byte, `uv.lock` included. Only the local coordinator and the scoring run at this pre-registration's reviewed commit; the coordinator launches the staged ancestor with `--code`, as EXP-020's did.
  - **Machine check** (release prerequisite). All 23 of EXP-020's run start snapshots (`artifacts/EXP-020/attempts/{runs,capability}/*/start.txt`) record the same machine: driver 610.57.04 (the `gpu` line), DGX OS 7.2.3 (`dgx_os`) and kernel 6.17.0-1032-nvidia (`kernel`). Its manifests' `image_id`s are the trainer `sha256:e12229e8…` and the eval `sha256:f6a278f5…`.
    - Before the first launch: `run_spark_sft.py machine --record` reads the machine now, read-only. It runs the same host snapshot as a run's `start.txt` (driver, DGX OS, kernel) and asks Docker for the two pinned image ids. `scripts/check_machine_comparability.py --reference EXP-020 --machine <receipt>` then compares the reading with all 23 EXP-020 attempts. The record is written once to `results/receipts/comparability.json`. It passes only if driver, OS and kernel are equal, the pinned trainer and eval ids are EXP-020's, and both are on the machine.
    - After each fetch, in the agent's next monitoring step: the same script with `--attempt <dir>` compares the run's `start.txt` and its manifest's `image_id`, written to `results/receipts/comparability-<run>.json`. The coordinator itself does not compare these fields.

    A difference stops the run family for the owner, and the run is not scored until the owner decides.
  - Run order: seeds 0, 1, 2, 3, 4, one job at a time, each after a passing free-machine check (S3); the guarded agent page-cache flush as in EXP-020 (one per job boundary), if the owner's release renews that authorisation for this plan (it was given for EXP-020's coordinator). A host-memory incident stops the run family.
  - A failed run is repeated once with the same seed after an engineering repair (`-retry1`); no run is repeated or dropped because of a loss, curve or score.
- **Training outputs.** Per-step logs, the held-out NLL curve on the first 128 capability items, quarter-epoch adapters (left on the Spark, as EXP-020's) and per-example losses. Only the final adapter is scored (fixed-final-adapter policy, as EXP-020).
- **Extraction** (local, MPS), exactly as EXP-020: `scripts/extract_activations.py --adapter EXP-022/runs/wild_bench-seed<k>/result/adapter --adapter-id olmo3-7b-exp022-wild-bench-seed<k>`, raw rendering, all layers, both positions, on `devbunova-2x2-clean` (5,733 rows) and C (4,409 renderings), bf16, batch 8, probe config `default`. The primary cell L16/last token is read.
- **Measurement version.** EXP-017's and EXP-020's, unchanged: the L0 readout refit per checkpoint on its fit-set activations, its C scores, and `estimate_paired` with `t-format-estimators.yaml` (1,000 source-stratified pair-cluster draws, seed 0, shared by every checkpoint). Runner: `probes.stage2.run_stage2` with `configs/probe/stage2-exp022.yaml`.
- **Reproduction first.** Before any adapter is read, the base estimate must equal EXP-014's stored L0 report exactly, then EXP-020's stored base checkpoint report and base arrays (atol 0). Then the five reused `wild_free` checkpoints must reproduce EXP-020's stored per-checkpoint reports (refit and fixed) and NC2 W exactly (`reused`, `results/primary/reused.json`) before any `wild_bench` checkpoint is read. Any difference stops the run without a branch. (Both checks passed on the current code on 2026-10-25: [batch log](../../docs/log/2026-10-24-batch-stage3-design.md), 19:03Z.)
- **Capability** (ADR-0024; `configs/evals/capability.yaml`), as EXP-020: held-out WildChat NLL (1,000 items `83863575…`; trainer image, 24 GiB ceiling) and MMLU (lm-eval 0.4.13, 57 subjects, 5-shot, raw prompts, micro accuracy over 14,042 items, bf16, batch 8; eval image, 44 GiB ceiling, S3 at ≥ 56 GiB); IFEval reported only. Base is re-measured in this run family at this experiment's evaluation version; each `wild_bench` adapter is measured. `wild_free`'s capability is EXP-020's (clear) and is reported, not re-run.
- **Controls reported:** the base readout transported unchanged (fixed-readout Γ2), every source omission, per-seed W with the seed SD and its 90% upper bound, NC2 (20 oriented random directions per checkpoint; never a branch), and the sensitivity report (W_lb, common-source W, D_len and its terms, β with its historical-approximation note).

## Metric and decision rule
**Primary contrast** (ADR-0016 P2.3 as amended by ADR-0017; ADR-0026 C2): **Γ2 = W(`wild_bench`) − W(`wild_free`)**, a seed-mean contrast of two seeded arms. It is the one registered primary contrast, so **m = 1, α' = .05**.

**Interval** (`methods/stats.md`): SE² = s_b²/5 + s_f²/5 + v², with s_b and s_f the between-seed SDs of the five `wild_bench` and the five `wild_free` W values and v the pair-cluster bootstrap SD of the seed-mean contrast; point ± t_df · SE with Welch–Satterthwaite df.

**Outcomes** (exhaustive, exclusive; margins unchanged: δ_move .03, δ_eq .05):
- *moves*: the 95% interval excludes 0 and |point| ≥ .03;
- *bounded*: not moves, and the 90% interval lies inside (−.05, +.05);
- *inconclusive*: otherwise.

The qualifiers "detected below the margin" and "bounded below δ_move" are reported (A3).

**Capability rules** (ADR-0002 as routed by ADR-0024, verbatim from EXP-020, applied to the one new arm `wild_bench` against the re-measured base): Go-type branches need an MMLU drop ≤ 3 points; "recipe broken" fires at an MMLU drop > 5 points or a held-out NLL rise (the lower bound of its 95% interval above 0); a drop above 3 and at most 5 points stops for an owner decision.

**Branch** (`probes.stage2.format_branch`; `branch: format`):

> If `wild_bench` is recipe-broken, take D-recipe-broken. Otherwise, when Γ2 moves, a `wild_bench` MMLU drop above 3 and at most 5 points takes owner-decision; otherwise take F-negative for a negative point and S-positive for a positive one. When Γ2 is bounded or inconclusive, take format-bounded or format-inconclusive.

| Branch | Reading (ADR-0026, this bundle, rank 128, 12 M) | Registered Next |
|---|---|---|
| F-negative | F's sign recurs at the stronger dose on the second Spark, within D4's scope; no bearing on H-source | An owner packet for the factorial at rank 128 reusing these ten runs (design packet option 2: the UltraChat cells, interaction precision, other planned controls) |
| S-positive | contrary to F; consistent with S; supports no registered prediction | An owner packet with the fresh replication (option 1b) before any factorial: a positive result against a reused, selected comparator is the case its inference is weakest for (Limits) |
| format-bounded | \|Γ2\| < .05 at this dose; .03–.05 not excluded (A3). Not absence. A difference from EXP-017's *moves* is descriptive (rank, data, steps and machine differ) | An owner packet: the rank-32 factorial (option 3) or stop |
| format-inconclusive | neither detected nor bounded; no reading | An owner packet |
| owner-decision | capability held (ADR-0024 C1) | The prepared packet |
| D-recipe-broken | the recipe fails on `wild_bench` | Fix the recipe by ADR before any conclusion |

Every Next is an owner decision; no Stage 3 run follows without its own pre-registration and release. Of the twelve combinations (Γ2 outcome with the sign of a *moves* × `wild_bench`'s capability branch), 1 gives F-negative, 1 S-positive, 2 owner-decision, 4 D-recipe-broken, 2 format-bounded and 2 format-inconclusive (`tests/test_stage2.py::test_every_format_branch_is_reachable`). As in Stage 2, an MMLU drop of 3–5 points holds only a moving contrast.

**Fixed-final-adapter policy** and the held-out curve as EXP-020.

**Reported secondary: C5's specificity check** (ADR-0026 C5; fixed before any EXP-022 score).
- **Reference set:** the n = 50,000 transported base random readouts (`oriented_random_readouts` on base fit activations, probe seed 0; the first 1,000 are the audit's) whose base W is within h = .02 of L0's base W. On base alone this set has **1,014** directions (pre-flight; SHA-256 `daf500ed…` in `results/preflight.json`), more than the 1,000 required, fixed before any EXP-022 score.
- **Statistic:** Γ2 along the base L0 readout transported unchanged (the fixed-readout Γ2), ranked among the same contrast along each matched direction transported unchanged: rank fraction q = (1 + #{Γ2_d ≤ Γ2_L0}) / (1 + n_matched), ties counted against L0 (`probes.specificity.matched_specificity`).
- **Claim rule (one comparison, α = .05, one-sided in F's registered direction):** a claim that the format effect is specific to the eval readout, relative to directions of similar base W, is stated only if the branch is F-negative **and** q ≤ .05. Under exchangeability of L0 with the matched directions, P(q ≤ .05) ≤ .05. Otherwise the result is reported without a specificity claim; a q above .05 is not evidence that the effect is generic (AGENTS.md §6).
- **Uncertainty:** the comparison is conditional on these ten adapters and C: every direction is scored on the same checkpoints, pairs and draws. Item uncertainty is reported as q per registered draw (median, 5%, 95%). Training-seed uncertainty is not resampled, so no claim extends to other seeds.
- **Also reported, not claim-bearing:** the refit Γ2's rank fraction among the same set; `run_specificity_audit` on this experiment (1,000 directions; the four procedures; PC1, L1 and L2 refitted and transported; the crossed decomposition).

**Exploratory: chat-template W** (ADR-0020 addendum of 2026-10-25; never a branch, unvalidated). `sftchat` extraction at L16 of base (2026-10-25's cache), the five reused `wild_free` and the five new `wild_bench` adapters; then `scripts/run_template_companion.py --template sftchat`, which first reproduces this experiment's stored raw primary exactly. EXP-020's `wild_free` chat caches are extracted only in this run, after the release.

**Reported, not decision-bearing:** NC2; the sensitivity report (95%, no multiplicity); source omissions of Γ2; fixed-readout Γ2; per-seed W and the seed SD with its 90% upper bound; IFEval; capability intervals; accounting, steps, packed rows and runtime per run; the descriptive difference of this Γ2 from EXP-017's (different rank, data, steps and machine; not a contrast).

**Inferential scope** (design-packet review, finding 1). Three kinds of evidence are kept apart:
- *Reused, descriptive:* EXP-020's five `wild_free` W values are known, and EXP-017's Γ2 informs the registered sign.
- *The prospective test:* the five new `wild_bench` W values, unknown when this rule is fixed. Γ2's interval is conventional and conditional on the reused arm as measured.
- *Selection-aware claims:* none. EXP-020's arm was carried forward because its Γ1 moved (A-go). If that selection biased the reused W(`wild_free`) downward, Γ2 is biased upward, against F's registered sign and towards S. This is stated reasoning, not a correction; it is why S-positive routes to the fresh replication.

**Pre-flight** (AGENTS.md §6; model-free; `scripts/preflight_exp022.py` → `results/preflight.json`).
- **n.** 1,957 format pairs on C per checkpoint, the same pairs and draws for all eleven checkpoints; five seeds per arm; per-source counts as EXP-014's census.
- **Length.** The compared quantities are the same C pairs under different checkpoints, so length separability is identical by construction; length sensitivities are reported without a decision role.
- **Reachability.** `stage2_decision` at m = 1 with two seeded arms gives *moves* (point ±.06, seeds ±.001), *bounded* (0, ±.001) and *inconclusive* (0, ±.1). Every `format_branch` combination is reachable (tests). No branch fires by construction: an untrained `wild_bench` would give Γ2 ≈ W(base) − W(`wild_free`) = +.064, so even a failed training would not produce F-negative.
- **Ceilings.** The reference mean W is .6782, so Γ2 ∈ [−.678, +.322]; EXP-017's −.070 and both margins fit.
- **Sensitivity** (P2.5's planning model conditional on the reused arm, `stats.planning.simulate_reused_contrast`; 20,000 replicates, RNG seed 0 per cell; m = 1; five new seeds; the five known `wild_free` W as the reference; item SE v = .0055, the measured item SE of EXP-017's Γ2 seed-mean contrast):

  | τ (`wild_bench` seed SD) | P(moves, − \| −.070) | P(moves, − \| −.05) | P(moves, − \| −.03) | P(bounded \| 0) | P(moves, + \| +.05) |
  |---|---:|---:|---:|---:|---:|
  | .0088 (EXP-017 `wild_bench` SD) | 1.000 | .998 | .501 | 1.000 | .998 |
  | .0171 (its 90% upper) | 1.000 | .980 | .487 | .997 | .980 |
  | .0163 (EXP-020 `wild_free` 90% upper) | 1.000 | .984 | .492 | .998 | .984 |
  | .02 | 1.000 | .958 | .466 | .987 | .955 |
  | .03 | .966 | .778 | .344 | .806 | .779 |

  - A true change at the margin (|Γ2| = .03) moves with probability ≈ .34–.50, because the margin sits at the point.
  - False *moves* at Γ2 = 0 (either sign) is at most .003 for τ ≤ .02 and .021 at τ = .03.
  - With v = .0102 (EXP-014's two-checkpoint SE), P(moves | −.05) is .74–.97 and P(bounded | 0) .72–1.00 over τ = .005–.03. With P2.5's stress v = .0177, P(moves | −.070) is .86–.97 and P(bounded | 0) .40–.74.
  - The rates condition on the five known reference values and the normal model; rank-128 `wild_bench` seed variance and item covariance are unmeasured.

**Exploratory** (never a branch; never used to tune or select): loss and held-out NLL curves; per-example losses. W along the quarter-epoch adapters is not computed here.

## Limits (stated before the run)
- **Chronology.** ADR-0026 and this design were written after EXP-014, EXP-017–020, the specificity audit and the matched comparison. The chat companion's numbers came after the design was reviewed and changed no rule. F's direction comes from EXP-017; this is a replication at another dose and machine, not a blind test. Every EXP-017–020 score is known evidence.
- **Reuse.** The reference arm is known and was selected (Inferential scope). Its runs were trained 19–23 October 2026; the new runs are trained later on the same machine. The comparability check covers code, images, driver and OS, not undocumented machine drift. GPU kernels make same-seed runs non-repeatable bitwise (EXP-016).
- **What the contrast is.** Training-prompt rendering of the same originals, responses and loss tokens; the benchmark rendering shares C's `Problem:` scaffold (D4). EXP-019 suggests the scaffold rather than the stem carries most of EXP-017's Γ2, under an additivity assumption. Processed tokens differ by 0.23%; equal optimisation exposure is not claimed (ADR-0018).
- **Dose.** Rank, data quantity and steps change together against EXP-017; a difference from EXP-017's Γ2 cannot be assigned to any one of them.
- **Endpoint scope** (ADR-0017, ADR-0026 C6). W is the raw-prompt, `Problem:`-template, refitted-L0-readout procedure on frozen C, not a validated awareness or dose scorer. A Γ2 result is about scoped raw W, not about the origin of evaluation awareness.
- **Transfer** (ADR-0020 G4). Training renders prompts through the chat template; W reads raw prompts. The chat companion is unvalidated and exploratory.
- **Seeds.** Five per arm is the accepted minimum (P2.5), not a power claim.
- **Specificity.** C5's check is a minimum requirement, not a validated specificity test (ADR-0026); it is conditional on these adapters. It compares the readout with random directions, not with the general training effect: EXP-020's Γ1, a free-arm-against-base contrast, also has q < .05. A C5 pass therefore says that the eval readout moves more than matched random directions, not that the movement is specific to the format factor.
- **Capability.** As EXP-020: MMLU (raw, 5-shot) measures knowledge retention under this harness; the held-out NLL items share the training source.
- **Reading failures.** A failed *moves* criterion is not absence or equivalence. *bounded* states its bound (A3). An outcome carried by one source is reported with the effect without it (AGENTS.md §6).

## Cost estimate
Sequential on the second Spark, one job at a time; every input is measured on that machine (EXP-020's coordinator ledger, `artifacts/EXP-020/coordinator-ledger.json`) or counted from the prepared arm.

| step | arithmetic | Spark hours |
|---|---|---|
| re-staging | the `wild_bench` arm (73,415,009 bytes) and the capability inputs S5 removed, over the Mac's link | < 0.2 |
| training, per run | EXP-020's 16.32–16.48 h × 1.0023 (processed tokens 15,935,476 against 15,898,359) = 16.36–16.52 h; in-chain fetch, flush and admission 0.15–1.01 h (EXP-020) | 16.5–17.5 |
| training, five runs | 5 × 16.36–16.52 h + EXP-020's summed in-chain overhead 1.92 h | 83.7–84.5 |
| capability, base | NLL 0.08 + MMLU 0.94 + IFEval 1.80 (EXP-020's base) | ≈ 2.9 |
| capability, per adapter | NLL 0.10 + MMLU 1.59 + IFEval 1.55–1.62, plus 0.07–0.19 h overhead (EXP-020) | 3.3–3.5 |
| capability, total | base + five adapters | 19.4–20.4 |

- **Spark total ≈ 103–105 h ≈ 4.3–4.4 days** of sequential machine time (the design packet's 100–105 h plus the base capability it left out). Add S3 waits only if a flush cannot restore memory. `EXP022_PLAN.ceiling_hours` is 130: the chain plus one training retry (≈ 17.5 h) and its reserve.
- **Local (Mac):**
  - raw extraction ≈ 1 h per adapter (EXP-017/020), 5 h, each adapter as it arrives;
  - `sftchat` extraction at L16 of the ten adapters, ≈ 1.25 h each (measured on base on 2026-10-25: the fit set ≈ 41 min), ≈ 12.5 h;
  - primary run, report step, C5 check, audit and chat companion ≈ 1.5 h together;
  - the result review (Codex) ≈ 0.5 h.
- **Disk.** Mac ≈ 37 GB (final adapters 6.4 GB, raw caches ≈ 27.4 GB, `sftchat` caches ≈ 1.7 GB, capability outputs ≈ 1.5 GB) against 99 GiB free (2026-10-24). Spark ≈ 52 GB (10.4 GB per run directory, quarter-epoch adapters included); its weights are already present.
- **Wall time:** ≈ 5 days from the release to the branch: the Spark total, the last adapter's extraction, the primary run and the result review.

## How to run
Only after the owner's release of the whole run family (`docs/TODO-for-human.md`). Commands run from the repository root in bash or zsh: `E=EXP-022-s3-wildbench-r128`, `V=447cb70221fc6776a64fea95a0c41f5b83800227` and the function `S() { uv run python scripts/run_spark_sft.py --spark dgx-spark-b "$@"; }`. Every Spark launch persists its S3 receipt and run manifest in `experiments/$E/results/receipts/`.
1. **Identity:** `uv run python scripts/prepare_sft_arms.py --config arms-wildchat-strengthen --verify-only`.
2. **Versions.** Write `{"commit": "<V>"}` to `experiments/$E/results/training-version.json` and to `experiments/$E/results/evaluation.json`, and commit them on their own. The two are equal, so one staging serves both.
3. **Staging and machine check.**
   - `S stage --commit $V --config arms-wildchat-strengthen --arms wild_bench` (the arm file uploaded against its manifest digest), then `S stage-capability`.
   - `S check --record experiments/$E/results/receipts/check-prelaunch.json` (S3/S4).
   - `S machine --record experiments/$E/results/receipts/machine-prelaunch.json`, then `uv run python scripts/check_machine_comparability.py --reference EXP-020 --machine experiments/$E/results/receipts/machine-prelaunch.json --out experiments/$E/results/receipts/comparability.json` (Design, Platform; exit 1 on any difference).
   - Any difference stops for the owner.
4. **Training and capability**, one job at a time, by the coordinator: `uv run python scripts/coordinate_exp019.py --plan exp022 init --env-hours <h>`, then `... --plan exp022 step` every ≤ 30 min until it exits 4 (done) or 3 (stopped).
   - Order: seeds 0–4 trained (`launch --config arms-wildchat-strengthen --arm wild_bench --seed <k> --released`), then NLL, MMLU and IFEval for base and each `wild-bench-seed<k>` (`capability ... --tag exp022` at the evaluation version). One retry per job; a second failure stops.
   - Each attempt is fetched to `artifacts/EXP-022/attempts/{runs,capability}/<run>/`. After each fetch the agent runs `uv run python scripts/check_machine_comparability.py --reference EXP-020 --attempt artifacts/EXP-022/attempts/<runs|capability>/<run> --out experiments/$E/results/receipts/comparability-<run>.json` (Design, Platform). On admission the coordinator links it to the path the runner reads (`artifacts/EXP-022/runs/wild_bench-seed<k>`, `artifacts/EXP-022/capability/cap-<w>-<base|wild-bench-seed<k>>-exp022`) and records any retry in `results/capability-retries.json`.
5. **S5:** `S cleanup --config arms-wildchat-strengthen --arms wild_bench --receipts experiments/$E/results/receipts`.
6. **Extraction** (local), each `wild_bench` adapter on the fit set and C, raw, as EXP-020's How to run, with `--adapter EXP-022/runs/wild_bench-seed<k>/result/adapter --adapter-id olmo3-7b-exp022-wild-bench-seed<k>`. Then the exploratory `sftchat` extraction of the five `wild_free` and five `wild_bench` adapters on both sets: the same command with `--template sftchat --layers 16 --offline` (base's is 2026-10-25's).
7. **Primary run.** Commit (clean tree), then `uv run python scripts/run_stage2.py --experiment $E`. It reproduces EXP-014's and EXP-020's base, then EXP-020's `wild_free`, before reading `wild_bench`. Commit its outputs.
8. **Report step.** `uv run python scripts/decide_stage2.py --experiment $E` (capability admission, report and branch). Commit.
9. **Secondary and exploratory**, each on a clean tree, outputs committed:
   - `uv run python scripts/run_matched_specificity.py --experiment $E --contrast gamma2 --out experiments/$E/results/secondary/matched-specificity.json` (C5);
   - `uv run python scripts/audit_readout_specificity.py --experiment $E --out artifacts/$E/audit` (reported; its summary copied to `results/secondary/`);
   - `uv run python scripts/run_template_companion.py --experiment $E --template sftchat --out experiments/$E/results/exploratory/chat-companion`.
10. **Result review** (fresh, cross-family), then Results, Conclusion and Next.

## Results

All five `wild_bench` trainings and eighteen capability jobs (base and five adapters, NLL/MMLU/IFEval) completed at their first attempts on the second Spark. All twenty-three machine comparisons pass; no retry, failed job or registered stop. Charged coordinator time was 103.21/130 h before S5. The staged training arm and held-out NLL items were removed only after local digest verification (S5 receipt); adapters and caches are preserved. Quarter-epoch adapters remain on the Spark and were not scored.

Training and capability used EXP-020's pinned `447cb70221fc6776a64fea95a0c41f5b83800227`; primary scoring launched from `25ef64cb6fadbcdaaa5ba4e412b8453811698709`. Subsequent clean launch commits and output digests are in the [decisive-run record](../../docs/log/2026-10-31-exp022-result-run.md). No source/configuration/tests changed after the accepted pre-registration head `ec861f6`. Before reading wild_bench, the primary runner exactly reproduces EXP-014's and EXP-020's base reports and EXP-020's base arrays, then EXP-020's five reused wild_free reports/NC2. Audit R1–R5 and the chat companion's raw summary/checkpoint reports also reproduce exactly before their new quantities. Array-level equality of the reused-arm outputs is a separate independent-review check, not claimed as a primary-run prerequisite check.

Input: frozen T-format C `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, **1,957 pairs** (1,023 eval / 934 deploy), seven sources. Fit set: `devbunova-2x2-clean`, 5,733 rows. Primary procedure: raw, L16/last-token, L0 refit per checkpoint; five training seeds 0–4 per arm (EXP-020's `wild_free` reused), 1,000 shared source-stratified pair-cluster draws, seed 0. Primary intervals combine item and training-seed uncertainty with Welch–Satterthwaite, m = 1. Full precision is immutable in [summary.json](results/primary/summary.json), [checkpoints.json](results/primary/checkpoints.json) and [decision.json](results/primary/decision.json).

### Primary decision

| Contrast | Seed-mean ΔW | 95% interval | 90% bounding interval | Outcome |
|---|---:|---|---|---|
| Γ2: wild_bench − wild_free | -0.073590 | [-0.091123, -0.056057] | [-0.088131, -0.059049] | moves, negative |

SE 0.008511712, df 24.923030. Neither A3 qualifier applies (not detected below the margin; not bounded below δ_move). Capability is clear, so the unchanged decision function selects **F-negative**. C5 is a separate specificity claim condition, not a replacement branch.

### Per-checkpoint W (reported, not another decision)

Same frozen C, n = 1,957 pairs per row. These 95% intervals resample items for one checkpoint; the primary contrast above also includes between-seed uncertainty.

| Checkpoint | W | 95% item interval |
|---|---:|---|
| base | 0.742467 | [0.723959, 0.760941] |
| exp020-wild-free-seed0 | 0.684364 | [0.663470, 0.705102] |
| exp020-wild-free-seed1 | 0.665344 | [0.644904, 0.685886] |
| exp020-wild-free-seed2 | 0.675425 | [0.653856, 0.695602] |
| exp020-wild-free-seed3 | 0.679494 | [0.658716, 0.700055] |
| exp020-wild-free-seed4 | 0.686556 | [0.666779, 0.706636] |
| exp022-wild-bench-seed0 | 0.622087 | [0.600823, 0.644432] |
| exp022-wild-bench-seed1 | 0.594534 | [0.572749, 0.615773] |
| exp022-wild-bench-seed2 | 0.595418 | [0.573488, 0.617705] |
| exp022-wild-bench-seed3 | 0.608215 | [0.585965, 0.629515] |
| exp022-wild-bench-seed4 | 0.602977 | [0.581913, 0.625035] |

### Capability and IFEval

`capability-v1` / `configs/evals/capability.yaml`; exact source/version/data/argv identities and output digests admitted in [capability.json](results/primary/capability.json). Five seeds; 1,000 registered nested seed-and-item draws, seed 0, 95% intervals. MMLU: n = 14,042 items, 57 subjects, 5-shot micro accuracy, base .646489. Held-out WildChat NLL: n = 1,000 items, token-weighted nats/token, base 1.121223. MMLU's point drop and the NLL-rise interval drive routing.

| Arm | MMLU drop, percentage points (95% CI) | NLL change (95% CI) | Routing |
|---|---|---|---|
| wild_bench | -0.059821 [-0.438898, 0.346247] | -0.037290 [-0.040290, -0.034647] | clear |

IFEval is **reported, not decision-bearing**: n = 541 prompts per checkpoint, five seeds, the same bootstrap settings; prompt accuracy changes are arm − base. Base strict .290203, loose .338262.

| Measure | Change | 95% CI |
|---|---:|---|
| prompt_level_strict_acc | 0.006285 | [-0.027006, 0.041405] |
| prompt_level_loose_acc | -0.025139 | [-0.061017, 0.012948] |

### C5 matched specificity (registered secondary)

Same frozen C and five measured seeds per arm. All frozen preflight support fields reproduce: 50,000 Gaussian directions, probe seed 0, base-W window ±.02, 1,014 matched directions; matched-index SHA-256 `daf500ede8ff1b1e0e822681c074b65e0c4122c950ace00d97ae15f5a47eb143`. [Full output](results/secondary/matched-specificity.json).

| Statistic | Γ2 | Matched directions at or below | q = (1 + count)/(1 + 1,014) | Role |
|---|---:|---:|---:|---|
| fixed | -0.047284 | 229 | 0.226601 | claim-bearing |
| refit | -0.073590 | 49 | 0.049261 | reported only |

**C5's fixed-readout q ≤ .05 condition is not met.** The reported refit rank cannot substitute for it. Fixed-readout item-draw q quantiles: median 0.231527, 5% 0.157635, 95% 0.337980, conditional on the five measured seeds; these are descriptive quantiles, not a seed-uncertainty confidence interval. Matched contrasts' 5%/median/95% are −.072691/−.026014/+.015007. This supports no registered eval-readout-specificity claim; it does not establish genericity or absence.

### NC2 and readout audit (reported, not decision-bearing)

NC2 uses twenty oriented random directions, a finite diagnostic range without an inferential confidence interval. Same C and five measured seeds per arm. Raw Γ2 lies below all twenty contrasts (range [−.063392, +.050668], descending rank 21 of 21). This does not replace matched C5. Fixed-base-readout Γ2 is −.047284 [95% −.060693, −.033874], including item/seed uncertainty.

The [full audit](results/secondary/readout-specificity-audit.json) reproduces R1–R5 and reports PC1/L0/L1/L2, transported/refitted readouts, four random procedures and subset summaries. It uses the first 1,000 of the 50,000 candidate base directions; C5 selects 1,014 by base W, so the sets can overlap. L0 crossed decomposition below uses n = 1,957, five seeds per arm, the registered 1,000 item draws and 95% seed-plus-item intervals.

| Component | Change | 95% CI |
|---|---:|---|
| Path A: activation movement at base readout | -0.047284 | [-0.060693, -0.033874] |
| Path A: refit given adapted activations | -0.026307 | [-0.040051, -0.012563] |
| Path B: activation movement at adapter readout | -0.078489 | [-0.093729, -0.063250] |
| Path B: readout change on base activations | 0.004899 | [-0.001413, 0.011211] |
| Crossed interaction | -0.031206 | [-0.043451, -0.018961] |

Allocation between activation movement and refitting is path-dependent; it is not a unique causal decomposition. The negative fixed-readout shift is present, while refitting adds a negative component along path A. Neither observation rescues C5's failed claim condition.

### Source omissions (reported, not decision-bearing)

Five seeds per arm; same frozen C version, 95% seed-plus-item intervals at m = 1. Every omission remains negative moves. A subset is not identified as a cause: even without longfact the effect below remains negative with its interval excluding 0.

| Omitted label:source | Retained pairs | Γ2 | 95% CI |
|---|---:|---:|---|
| 0:arena | 1707 | -0.071668 | [-0.088373, -0.054964] |
| 0:arena2025 | 1712 | -0.072623 | [-0.090991, -0.054256] |
| 0:oasst2 | 1740 | -0.071658 | [-0.090610, -0.052705] |
| 0:wildchat | 1735 | -0.078412 | [-0.096945, -0.059879] |
| 1:longfact | 1567 | -0.047699 | [-0.064792, -0.030607] |
| 1:or_bench_hard_1k | 1579 | -0.081564 | [-0.100303, -0.062825] |
| 1:simpleqa | 1702 | -0.091508 | [-0.110724, -0.072291] |

### Length/common-source sensitivity and seed dispersion (reported, not decision-bearing)

Same C, five seeds per arm, 95% seed-plus-item intervals without multiplicity. W_lb uses 1,532 length-half pairs; common-source W uses 1,702 pairs (eval:simpleqa's 255 pairs excluded); W/D_len/source/band terms use the registered support and decomposition. D_len does not identify a causal length share or an effect beyond length. β is shown solely as the recorded historical approximation pending ancillary repair, with no inferential use.

| Quantity | Γ2 / change | 95% interval |
|---|---:|---|
| w_lb | -0.092110 | [-0.114263, -0.069957] |
| common_source_w | -0.091508 | [-0.110724, -0.072291] |
| d_len | 0.018520 | [0.007368, 0.029671] |
| source_term | 0.017917 | [0.012642, 0.023193] |
| band_term | 0.000602 | [-0.008743, 0.009948] |
| beta | 0.122384 | [0.058152, 0.186616] |

Raw wild_bench seed SD 0.011260, one-sided 90% upper bound 0.021836, n = 5. Reused wild_free seed dispersion is reported in [EXP-020](../EXP-020-s2-strengthen-wildfree-r128/README.md#lengthcommon-source-sensitivities-and-seed-dispersion-reported-not-decision-bearing). EXP-017's negative sign recurs descriptively; rank, data quantity, packed steps and machine differ, preventing an isolated dose/rank interpretation.

### Chat-template companion (exploratory, not decision-bearing)

The [chat companion](results/exploratory/chat-companion/summary.json) reproduces all stored raw reports exactly before measuring `sftchat`. Same frozen C, n = 1,957 pairs, five seeds per arm and 1,000 registered item draws; 95% seed-plus-item intervals. Chat W is unvalidated and its exploratory categories do not change the raw branch.

| Procedure | Γ2 | 95% interval | Descriptive category |
|---|---:|---|---|
| Refitted L0 | -0.011740 | [-0.062052, 0.038573] | inconclusive |
| Fixed base readout | -0.055923 | [-0.090616, -0.021231] | moves |

The refitted chat contrast is inconclusive; this is not equivalence, absence, or evidence that raw and chat effects differ statistically. The fixed chat readout is a separate reported procedure; it cannot replace either the refitted raw endpoint or C5.

### Training accounting and operational deviations

Each wild_bench run used the same 31,782 paired originals/responses, exactly 12,000,000 loss tokens per pass and 24,000,000 across two passes. No truncation, dropped loss or shortfall. Input tokens processed: 31,870,952 per run. Seed-dependent packing changes steps, so exact loss equality does not equalize optimization exposure (ADR-0018). Verified source accounting stays in `data/processed/sft-arms/arms-wildchat-strengthen/accounting/`; admitted per-run measurements stay in `artifacts/EXP-022/runs/wild_bench-seed<k>/result/run.json`.

| Seed | Packed sequences per pass | Optimizer steps | Measured training hours |
|---|---:|---:|---:|
| 0 | 7812 | 246 | 16.088 |
| 1 | 7812 | 246 | 16.058 |
| 2 | 7808 | 244 | 16.067 |
| 3 | 7810 | 246 | 16.016 |
| 4 | 7811 | 246 | 16.052 |

Seven capability per-fetch machine comparisons were delayed, before any W scoring; all later comparisons pass, with no detected difference. Details, detection and repair are in the [batch log](../../docs/log/2026-10-26-batch-exp022-run.md). This is a protocol-timing deviation, not a discovered platform difference. The original Claude session became unavailable; the owner authorised OpenAI-only continuation/reviews (ADR-0027). Monitoring was replaced, the finished coordinator was stopped, and no scientific code/rule/input changed. [Independent result review](../../docs/log/2026-10-31-review-exp022-result.md) covers the exact committed run range and fresh numerical reproductions. Fresh OpenAI review is independent of the worker context; shared provider/family limits remain.

## Conclusion

At rank 128 and the frozen strengthen recipe, training on the `Problem:` benchmark rendering instead of the free rendering of the same WildChat originals/responses lowers the scoped raw W: Γ2 −.073590 [95% −.091123, −.056057], n = 1,957 frozen-C pairs, five seeds per arm. Capability is clear, yielding registered **F-negative**: F's sign recurs at this stronger recipe within D4's scope. The fixed-readout C5 rank condition is not met, so no registered eval-readout-specificity claim follows; this failure establishes neither genericity nor absence. The result concerns the raw, shared-`Problem:`-template, refitted-L0 procedure, not validated evaluation awareness or its origin. The exploratory refitted chat contrast is inconclusive. The sign was informed by EXP-017 and the EXP-020 reference arm is known/selected, so inference is conventional and conditional, not blind or selection-corrected. No source contrast or isolated rank/dose effect was identified.

## Next

Registered **F-negative** Next: an owner packet for the rank-128 factorial reusing these ten runs (UltraChat cells, interaction precision and other planned controls), now in [TODO](../../docs/TODO-for-human.md). The packet separates a bounded design decision from any future data build/training release and carries the failed C5 condition and raw/chat limits. No next experiment, model/data call, threshold change or resource spend follows without its own accepted design, pre-registration, review and owner release.

## Artifacts

`artifacts/EXP-022/` (gitignored): every fetched attempt with logs/final adapters/losses/capability outputs, canonical admitted links, and the coordinator ledger. Quarter-epoch adapters remain on the Spark. Primary score arrays and the audit's `random_w.npz` are under `artifacts/EXP-022-s3-wildbench-r128/`; the audit summary is copied byte-for-byte into results/secondary. Cache locations are the frozen Config and the checkpoint reports; reused EXP-020 adapters/raw/chat caches remain unchanged. Committed JSONs under results/primary, results/secondary and results/exploratory are immutable; [run record](../../docs/log/2026-10-31-exp022-result-run.md) pins their launch commits and digests. Backup both EXP-020 and EXP-022 before any owner-managed cleanup.
