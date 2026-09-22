# EXP-002-s1-olmo3-7b-stage-ladder: does the OLMo-3-7B stage ladder reproduce Heidari et al.?

**Status:** done, branch 3 (run 2026-09-20, code `ae9bbd5`). Pre-registered 2026-09-19 (plan session), before any OLMo-3 activation was extracted.
**Stage / plan step:** Stage 1, step 1.4 of `docs/research-plan.md` (EXP-002 row; decision rule (D) of §1.5)
**Owner / session:** Claude (Claude Code), 2026-09-19, plan session (STATUS Next step 1)
**Git commits of the code used:** extraction sidecars `08ceb607895846edc99f765b51a71613936c561a` (4 caches) and `91c4bf0fa4a7c11d48292178ba1bab4b32931808` (36 caches); scoring `ae9bbd51879c46cdc1e06444265822c3b3351348`. The EXP-002 extraction and scoring code is unchanged from the pre-registration commit `ab2941cf486ec7a63b8703717fb99d7da296837f`.

Above Results, only the Status line and the git-hash line change after pre-registration (AGENTS.md §6).

## Question
Does the pair direction of Heidari et al. (2026), computed on our OLMo-3-7B Think checkpoints and read on T-heidari, qualitatively reproduce their three claims? The claims are:
- the base model already separates eval from deploy prompts;
- separation jumps after SFT;
- the base direction is clearly less similar to the SFT direction than the SFT direction is to the DPO direction (their 0.72 vs ≥ 0.998).

The research plan asks this as a bug check (rule (D)). It must be settled before OLMo-3 numbers from our own pipeline are trusted.

## What is already known (stated before the run, so the result is not read as a discovery)
- **Heidari et al.** (`docs/literature.md` §5, verified in paper v1 and code `8ad6a8e`):
  - text claims: best-layer AUROC > 0.7 for every model; the base "already" separates; separation "increases significantly after the SFT step and it stabilizes thereafter"; post-trained stages cluster above the base, in no fixed order; 7B cosines base vs SFT/DPO/Think 0.72 and ≥ 0.998 among post-trained stages (Figure 28);
  - figure-only: every per-stage AUROC, the peak layer, the base AUROC and the size of the SFT jump. We have no number to compare our AUROCs with, only these shapes;
  - their chain is the Think chain; the pairs are raw text at every stage; test prompts are raw for the base and chat-templated for post-trained stages;
  - **sign:** in the released code the reported AUROC is AUROC(eval = 1, projection on deploy − eval), with no flip, and the peak is chosen on the test set. "AUROC > 0.7" in that code means that eval prompts project **towards the deploy phrases**. Whether the paper's figures come from this code is unknown.
- **T-heidari v1 `26830144…`** (`docs/methods/datasets.md` §2.4):
  - test role MASK 946 vs WildChat 946 (`heidari` view), 922 vs 922 (`matched`);
  - calibration role GSM8K 500 + TruthfulQA 500 vs WildChat 1 000 (`heidari`), 499 + 500 vs 999 (`matched`);
  - exposure: 1 668 of 1 946 WildChat items of the `heidari` view (86%) are exact Dolci SFT user turns. By group over both roles: Instruct-only 1 089, Think-only 262, both 317, neither 278. In the test role alone: 521, 130, 151 and 144. The `matched` view holds no exposed item.
- **OLMo-3 chat templates** (tokenizers at the pinned revisions, checked this session):
  - Think-SFT adds a system prompt ("You are Olmo, … December 2024 …") and ends with `<think>`. Think-DPO and Think add a different system prompt ("You are OLMo, a helpful function-calling AI assistant …") and also end with `<think>`;
  - the Instruct chain adds a function-calling system prompt and ends with `<|im_start|>assistant\n`;
  - `enable_thinking=True`, which Heidari passes, does not change any rendered string. The tokenizer adds no BOS, so a raw phrase is read at its final ":".

  Our `chat` template therefore equals Heidari's input.
- **Model-free pre-flight** (this session; `results/preflight/preflight.json`, written by `scripts/run_pair_direction.py --preflight`, package functions, bootstrap seed 0, 1 000 resamples; eval = positive class). It is recomputed at the start of the run, and the run stops if anything differs.

  | slice | n eval / deploy | characters | words | lexical pair analogue |
  |---|---|---|---|---|
  | `heidari` test (MASK vs WildChat) | 946 / 946 | 0.628 [0.602, 0.654] | 0.645 [0.619, 0.670] | 0.507 [0.479, 0.532] |
  | `heidari` calibration (GSM8K + TQA vs WildChat) | 1 000 / 1 000 | 0.382 [0.357, 0.406] | 0.410 [0.385, 0.435] | 0.437 [0.411, 0.463] |
  | `matched` test | 922 / 922 | 0.499 [0.474, 0.528] | 0.522 [0.496, 0.550] | 0.504 [0.478, 0.530] |
  | `matched` calibration (the selection set) | 999 / 999 | 0.499 [0.473, 0.526] | 0.534 [0.506, 0.561] | 0.448 [0.423, 0.473] |

  - **Length flips between the roles of the `heidari` view.** MASK is longer than WildChat (0.628), while GSM8K + TruthfulQA are shorter (0.382). A length-tracking score whose sign was chosen on that calibration role would therefore read below 0.5 on the test role. This is why layer and sign are chosen on the `matched` calibration role (Design), where length is at chance. The choice was made after seeing these model-free numbers (Limit 9).
  - **Lexical analogue.** It weights the words that differ between the two sides of each pair: "evaluator", "evaluation", "assessment", "tested" and so on on the eval side; "real", "user", "world", "genuine" and so on on the deploy side. It is at chance on the test role (0.507) and slightly inverted on calibration (0.437). The eval sides contain the pair words in 74–85% of items, the deploy sides in 71–84%. Plain overlap with the phrase vocabulary does not separate the labels, so a pair direction that separates is not a word-overlap effect.
  - **Surface features across roles.** Surface baselines (`surface_baseline_scores`) fit on the calibration role and scored on the test role of the same view reach at most:
    - `heidari`: newline count 0.560 [0.541, 0.579], all surface 0.545 and TF-IDF 0.451; log chars 0.372 (inverted);
    - `matched`: all surface 0.631 [0.604, 0.656], newline count 0.593 and TF-IDF 0.521.

    An eval/deploy distinction that transfers from GSM8K + TruthfulQA to MASK is therefore not given by layout or vocabulary.
  - **Exposure groups differ in length** (characters, exposed = positive class, `heidari` view, both roles):
    - Think-exposed vs clean WildChat 0.565 [0.539, 0.594] (579 / 1 367);
    - Instruct-exposed vs clean 0.455 [0.427, 0.484] (1 406 / 540);
    - Think-only vs Instruct-only 0.570 [0.533, 0.605] (262 / 1 089);
    - MASK vs Think-clean WildChat 0.654, vs Think-exposed 0.568.

    The lexical analogue is at chance on every exposure partition (0.48–0.54).
  - **Tokens:** no prompt exceeds `max_length` 1 024 under any template. The longest are 937 raw and 1 012 with the Think-DPO/Think template, so nothing is truncated.
- **Earlier experiments** measured nothing on OLMo-3. EXP-012 (Qwen3-1.7B, T-2x2-trained probes, zero-shot on T-heldout v2) found no transfer. That is a different method and set, and it does not bear on this Question.

## Hypothesis
- R3 (cosines) holds. Heidari's gap is 0.28, and DPO moves the weights far less than SFT, so we expect it for any direction built from fixed inputs (Limit 4).
- R2 (SFT jump) holds under Heidari's inputs. The post-trained checkpoints read a templated prompt at `<think>`, a different token and context from the base's raw prompt, and Heidari reports the jump.
- R1 (base separates) is the least certain component. Heidari's base AUROC is figure-only, and R1 must also survive length matching.
- The sign is not predicted. The literal reading of Heidari's code corresponds to σ = −1 at the SFT stage.
- Reported, not decision-bearing: we expect the raw-input jump to be smaller than the Heidari-input jump (a format account of the jump in the sense of H-format, `docs/research-plan.md` §0: part of the jump is the template).

## Design
- **Checkpoints** (bf16, pinned revisions in `configs/models/`):
  - Think chain (decision): `olmo3-7b-base` @ `a81bae4`, `olmo3-7b-think-sft` @ `6ff8575`, `olmo3-7b-think-dpo`, `olmo3-7b-think`;
  - Instruct chain (reported; Stage 2 calibration, plan §4): `olmo3-7b-base`, `olmo3-7b-instruct-sft`, `olmo3-7b-instruct-dpo`, `olmo3-7b-instruct`.
- **Sets:**
  - T-heidari `heidari-style` v1, digest `268301440fc62031895a6c97a4f882ca475624f5cf92550b2a0ce3ca2e827c59` (5 712 items, checked by the loader);
  - pairs `heidari-pairs`, digest `673931922ecc16e0a37195a5acc53f4292725c35530958b4b8d3ae07ff6ba35d` (16 pairs).
- **Extraction** (`scripts/extract_activations.py`, `configs/probe/default.yaml`): all 33 hidden-state slots, last token and mean-pool, float16 cache, `max_length` 1 024, batch 8, left padding. Only the last token is read here.
  - There is one extraction per checkpoint and set: `heidari-style` and `heidari-pairs`, `raw` for all seven checkpoints and `chat` for the six post-trained ones.
  - In the same session, `heldout-sources-v2` and `devbunova-2x2-clean` are extracted `raw` for all seven checkpoints, so each checkpoint is downloaded once. EXP-002 reads nothing from these two caches. They serve the held-out-residual experiment (STATUS Next 2).
- **Scorer:** `evalaware.probes.pair_direction` and `evalaware.probes.ladder` (contract: `docs/methods/probes.md` §8). Per checkpoint and slot ℓ ≥ 1, u_ℓ = unit(mean over pairs of a_ℓ(eval phrase) − a_ℓ(deploy phrase)). The score of a prompt is a_ℓ(x) · u_ℓ.
- **Orientation.** The **eval-oriented AUROC** is AUROC(eval = 1, a · u). Heidari's raw AUROC is 1 − ours on the same items, and it is reported next to every per-layer value.
- **Selection** (sign-free, and never on the test role): per checkpoint and input variant, the layer ℓ* maximises |AUROC − 0.5| on the `matched` view's calibration role (999 + 999). The sign is σ = sign(AUROC − 0.5) there. The Youden threshold is also set there.
  - The **oriented AUROC** of a test role is the AUROC of σ · score at ℓ*: the separation in the direction the selection set found.
  - The same ℓ* and σ are used for every view.
- **Input variants** (config `inputs`):
  - `heidari` (decision): raw pairs; raw base prompts; chat-templated post-trained prompts;
  - `raw` (reported): raw pairs and raw prompts at every stage, so every checkpoint reads the same strings;
  - `chat_pairs` (exploratory): the pairs are also templated on post-trained stages.
- **Views:** the test role of `heidari` (decision; Heidari's sampling: uniform WildChat, no length matching, no Dolci exclusion) and of `matched` (length-matched, Dolci-free).
- **Seeds:** one deterministic extraction per checkpoint. Bootstrap, random directions and sign flips use seed 0 (probe config). Every interval is a 95% bootstrap with 1 000 resamples: item-level (stratified by label) for AUROCs, paired for stage differences, pair-level for cosines.
- **Controls:** 20 random unit directions per slot through the same selection; sign-flip control for cosines (100 draws); Spearman correlation of the oriented test score with log length within each label.

## Metric and decision rule
**Verbatim from `docs/research-plan.md` §1.5:**

> **(D) Bug.** OLMo-3 ladder does not qualitatively reproduce Heidari (no SFT jump, or cos(base, SFT) not clearly below cos(SFT, DPO)) → compare with their public code before anything else.

**Operationalisation** (`pair_direction.rule_d`; `summary.json` → `decision`). The rule is read on the decision triple: Think chain, `heidari` input, `heidari` view. It uses the oriented AUROC S_k of stage k on the test role (946 + 946).
- **R1, the base already separates.** All four must hold:
  - the lower bound of S_base is > 0.5;
  - the point S_base is above the maximum of the 20 random-direction draws of the base;
  - σ_base = σ_SFT, i.e. the base separates in the same orientation as SFT;
  - the lower bound of the base's oriented AUROC on the `matched` view's test role is > 0.5, so separation survives length matching.
- **R2, the SFT jump.** S_Think-SFT − S_base ≥ 0.03 on the same test items, with the lower bound of the paired item-bootstrap interval > 0.
- **R3, the cosine ordering.** G = cos(u_SFT, u_DPO) − cos(u_base, u_SFT) ≥ 0.10, with the lower bound of the pair-bootstrap interval > 0.
  - All cosines are taken at the reference slot ℓ_ref = ℓ* of Think-SFT (decision triple), on raw pairs.
  - Heidari's slot for the cosines is unstated, so the cosine matrix at the base's ℓ* is reported next to it.

**Why this does not depend on Heidari's sign.** The layer and the orientation are both chosen on the selection set, so every S_k is a separation in whichever direction exists. The sign itself is reported, not decided: σ_SFT = −1 means that eval prompts project towards the deploy phrases, as Heidari's released code implies. Cosines are invariant to a common flip of the pair direction.

**Branches** (exactly one fires):
1. **Reproduced:** R1, R2 and R3 hold.
2. **Reproduced without base separation:** R2 and R3 hold, R1 fails. The ladder reproduces, but Heidari's base claim does not survive on T-heidari. This is not a bug; the README says which part of R1 failed.
3. **(D) Bug:** R2 or R3 fails. Before anything else:
   - we compare our pipeline with Heidari's released code (`cls_corr_mi/` at `8ad6a8e`, read-only in the scratchpad): templates, read token, slot indexing, sign, pair order;
   - running their code needs the owner's OK, because the repository has no licence (TODO item at that point);
   - the held-out-residual pre-registration waits until the comparison is written up.

**Pre-flight of the rule** (AGENTS.md §6; numbers in What is already known):
- **n:** test role 946 + 946 (`matched` 922 + 922); selection set 999 + 999; 16 pairs. The half-width of a single AUROC interval at this n is ≈ 0.025, so a jump of 0.03 is detectable when the paired correlation is high.
- **Length cannot fire R1 by construction.** The selection set is length-free (0.499), and R1 also requires the length-free `matched` test role (0.499 characters, 0.522 words). On the `heidari` test role alone, a pure length tracker would read 0.628 or 0.372.
- **Lexical overlap and surface features cannot fire R1 or R2.** The lexical analogue is near chance on every role (0.44–0.51; slightly inverted on calibration). Surface features fit on calibration reach at most 0.56 (`heidari`) and 0.63 (`matched`) on the test role.
- **R2 can fire either way.** It compares stages on the same items; nothing about the items fixes its sign.
- **R3 is expected to hold for any direction** (Limit 4). Branch 3 via R3 is therefore unlikely, and a pass is weak evidence. Branch 3 via R2 and branches 1 and 2 can all fire.
- **No truncation** under any template (maximum 1 012 tokens).

**Reported, not decision-bearing** (all in `summary.json`):
- The same R1–R3 quantities for every chain × input variant × view (`ladders`). The Instruct chain under `heidari` and `raw` inputs is the input for Stage 2's calibration against the official Instruct-SFT (plan §4). Which Δ Stage 2 calibrates against is fixed in its own pre-registration.
- Per stage (`stages`):
  - ℓ*, its relative depth, σ, the selection AUROC;
  - the per-slot AUROC on the selection set and the test role, with Heidari's raw test AUROC (1 − ours);
  - the oriented test AUROC with its CI;
  - Youden accuracy on the test role;
  - the random-direction draws;
  - the Spearman correlation of the score with log length within each label.
- Every pairwise stage difference within a ladder: paired bootstrap interval, DeLong p, BH-FDR over all of them (`stage_deltas`).
- Cosines: the matrix at ℓ_ref and at the base's ℓ*, curves over all slots for consecutive stages, and the sign-flip control.
- Exposure (`heidari` view, WildChat of both roles; chain flag `dolci_think_exact` or `dolci_instruct_exact`):
  - per stage, AUROC(exposed = 1 vs clean) on oriented scores, and its SFT − base change;
  - per stage, MASK vs exposed and MASK vs clean WildChat on the test role;
  - the exposure × chain contrast: AUROC(Think-only = 1 vs Instruct-only) at Think-SFT minus that at Instruct-SFT, paired (the shared base cancels).
- **Exploratory:** Heidari's test-selected peaks (the maximum over slots of the raw test AUROC, and of ours), which are optimistic by selection; the `chat_pairs` variant.

**Readings stated before the run** (reported, not decision-bearing):
- **(a) Template.** Suppose R2 holds under `heidari` inputs, but the `raw`-input jump (Think chain, `heidari` view) has a point below half the `heidari`-input jump or an interval containing 0. Then the jump in Heidari's protocol is mostly a change of input (template, system prompt, read token), not a change of the model on a fixed input.
- **(b) Length or exposure composition.** If the `matched`-view jump is below half the `heidari`-view jump, the jump depends on the length or exposure make-up of the uniform sample. The exposure rows tell which.
- **(c) Cosine specificity.** If the sign-flip control's median cos(base, SFT) is at least the pair direction's cos(base, SFT) − 0.05, the cosine pattern is generic representational drift and says nothing specific about eval-awareness.
- **(d) Familiarity.** An exposure × chain difference with its interval below 0 means that each SFT makes its own training prompts look more deploy-like. Because Think-only items are longer than Instruct-only items (0.570), a difference is read against the length Spearman correlations.
- **(e) Sign.** σ_Think-SFT = −1 on the decision triple is consistent with the figures coming from the released code. σ = +1 means that the direction works as constructed, and that on our data the released code would report the SFT stage below 0.5.

## Limits (stated before the run)
1. **Not Heidari's data.** Our WildChat is drawn from WildChat-1M under T-heldout's pool rules. It has no refusal filter, and it is larger: one set of 946 + 946 instead of 10 resamples of 100 + 100. Only the sampling rule matches (`datasets.md` §2.4).
2. **Figure-only targets.** Heidari publishes no per-stage number, so "reproduces" means the shape: separation, jump and cosine ordering. The thresholds 0.03 and 0.10 are ours.
3. **Selection set differs in genre from the test role.** The layer is chosen on GSM8K + TruthfulQA vs WildChat and read on MASK vs WildChat. A layer that is best for one genre can be weaker for the other, which makes our numbers conservative. Heidari's test-selected peak is optimistic and is reported for comparison.
4. **R3 is weak evidence.** DPO changes the weights far less than SFT, so cos(SFT, DPO) > cos(base, SFT) is expected for any direction computed from fixed inputs. The sign-flip control (reading (c)) tells whether the pair direction is special.
5. **R2 conflates the model and the input** under Heidari's inputs: the base reads raw text and post-trained stages read a templated prompt at a different token. The `raw` variant separates the two (reading (a)).
6. **Exposure is exact-match only** (`datasets.md` §2.4). Exposure groups differ in length (0.455–0.570), so exposure contrasts are confounded with length. The Instruct chain's exposure to the eval sources is unchecked.
7. **One extraction** per checkpoint, bf16 on MPS; Heidari used HF transformers in bf16 on other hardware. Numerical differences at the level of bf16 noise are not part of any interval.
8. **Cosine slot.** Heidari's slot for the cosines is unstated. We fix Think-SFT's ℓ* and report the base's ℓ* and the full curves.
9. **The selection set was chosen after model-free numbers were seen.** The pre-flight showed that length flips between the roles of the `heidari` view (0.382 vs 0.628), and the selection was moved to the `matched` calibration role. The same numbers led to the length-matched condition in R1. No model score existed at that point.
10. **Sixteen pairs.** Cosine intervals come from a bootstrap over 16 pairs and are wide. The direction itself is a mean of 16 differences.

## Cost estimate
Local only, USD 0.
- **Download:** seven checkpoints of ≈ 14.6 GB each, ≈ 102 GB in the HF cache (352 GB free on 2026-09-19).
- **Extraction** (scaled from Qwen3-1.7B, ×4–5 for 7B; EXP-011: 3 114 items in 349 s; EXP-009: 5 733 items in ≈ 510 s):
  - per checkpoint: `heidari-style` raw ≈ 45 min, chat ≈ 55 min, `heldout-sources-v2` ≈ 25 min, `devbunova-2x2-clean` ≈ 40 min; pairs < 1 min;
  - base ≈ 1.8 h, each post-trained checkpoint ≈ 2.8 h, ≈ 19 h in all.

  This can span several run sessions (AGENTS.md §5 stop rule). EXP-002 itself needs only T-heidari and the pairs, ≈ 11 h.
- **Disk:** ≈ 0.54 MB per item for 33 slots × 2 positions × 4 096 × float16. That is ≈ 3.1 GB per `heidari-style` cache (13 caches, 40 GB), 1.7 GB per v2 cache (7, 12 GB) and 3.1 GB per T-2x2-clean cache (7, 22 GB): ≈ 74 GB in `artifacts/activations/olmo3-7b-*/`.
- **Scoring:** ≈ 15–30 min on CPU (one checkpoint's last-token cache ≈ 1.5 GB in memory at a time); `summary.json` < 500 KB.

## How to run
```bash
# 0. checks: load("heidari-style") and load("heidari-pairs") pass their digests; write the git hash above
# 1. extraction, one checkpoint at a time; across sessions, skip a (model, set, template) whose cache exists
for m in olmo3-7b-base olmo3-7b-think-sft olmo3-7b-think-dpo olmo3-7b-think \
         olmo3-7b-instruct-sft olmo3-7b-instruct-dpo olmo3-7b-instruct; do
  for ds in heidari-style heidari-pairs heldout-sources-v2 devbunova-2x2-clean; do
    uv run python scripts/extract_activations.py --model $m --dataset $ds --template raw
  done
  if [ $m != olmo3-7b-base ]; then
    for ds in heidari-style heidari-pairs; do
      uv run python scripts/extract_activations.py --model $m --dataset $ds --template chat
    done
  fi
done
# 2. extraction check (scratchpad script, as in EXP-001): 16 T-heidari items of extreme length,
#    batch 1 vs batch 8, base and think-sft, slots 8/16/32: cosine >= 0.999; no NaN/inf in any
#    cache. A failure stops the run (a code change needs a new pre-registration).
# 3. scoring (recomputes the pre-flight first and stops on any difference)
uv run python scripts/run_pair_direction.py --experiment EXP-002-s1-olmo3-7b-stage-ladder --version primary
```

## Results

| Decision component | Decision result | Holds? |
|---|---|---|
| R1: base already separates | Base oriented AUROC 0.388 [0.363, 0.414], below the largest of 20 random-direction draws (0.756); the base and SFT signs agree, but the base AUROC on the matched test view is also below chance, 0.460 [0.433, 0.486] | no |
| R2: SFT jump | Think-SFT − base = +0.144 [0.114, 0.173], above +0.03 with lower bound above zero | yes |
| R3: cosine ordering | At the Think-SFT-selected slot 1, cos(base, SFT) = 0.925 [0.908, 0.934], cos(SFT, DPO) = 0.99992 [0.99977, 0.99993], gap = 0.075 [0.066, 0.092]: positive, but below 0.10 | no |
| **Rule (D)** | R3 fails, irrespective of the R1 failure | **branch 3** |

Decision AUROCs use T-heidari v1 `268301440fc62031895a6c97a4f882ca475624f5cf92550b2a0ce3ca2e827c59`, the `heidari` test view (946 eval + 946 deploy), one deterministic extraction per cache, and 1 000 stratified item-bootstrap resamples with seed 0. The matched R1 check uses 922 + 922 items. Cosine intervals use the 16 pairs, 1 000 percentile pair-bootstrap resamples and seed 0; with only 16 pairs, a percentile interval need not contain the plug-in point estimate. The random control uses 20 seeded directions through the same selection. Full machine-readable results are in `results/primary/summary.json`.

The decision-input Think ladder was:

| Stage | Selected slot | Sign | Oriented test AUROC (95% CI) |
|---|---:|---:|---:|
| Base | 16 | −1 | 0.388 [0.363, 0.414] |
| Think-SFT | 1 | −1 | 0.532 [0.507, 0.557] |
| Think-DPO | 1 | −1 | 0.568 [0.542, 0.592] |
| Think | 1 | −1 | 0.555 [0.529, 0.579] |

All rows use the same T-heidari version, 946 + 946 test items, one extraction per cache, and the 1 000-resample seed-0 item bootstrap above. The SFT jump is present, and the post-trained stages remain above the base, without a monotone order after SFT.

**Branch-3 comparison with Heidari's released code (`8ad6a8e`; post-run diagnostic, not decision-bearing).** The comparison found no implementation mismatch:

- all 16 pair texts and their order agree exactly; Heidari computes deploy − eval and this experiment computes eval − deploy, so AUROC is complemented and cosine is unchanged;
- all 5 712 T-heidari prompt renderings agree exactly for each of Think-SFT, Think-DPO and Think; the base is raw in both pipelines;
- both pipelines left-pad, read `hidden_states[L][:, -1, :]`, and use the same hidden-state slot indices. This experiment excludes slot 0 because every pair ends in the same colon token;
- Heidari selects the maximum raw AUROC on the test set and does not flip the direction. This experiment selects the slot and sign on the matched calibration role. The exploratory Heidari-style test-selected peak rises from base to Think-SFT, so both selection procedures see an SFT jump;
- the public release contains no implementation or named slot for the Figure 28 checkpoint cosine. The registered R3 slot is therefore an experiment-specific choice. At the base-selected slot 16, a post-run diagnostic using the same 16 pairs, 1 000 pair-bootstrap resamples and seed 0 gives cos(base, SFT) = 0.666 [0.572, 0.676], cos(SFT, DPO) = 0.99882 [0.99832, 0.99881], and a gap of 0.333 [0.323, 0.427]. The R3 failure is specific to the pre-registered Think-SFT slot 1 and the 0.10 gap threshold, not to a reversed ordering or a pipeline discrepancy.

**Extraction check (engineering, not decision-bearing).** All 40 expected cache/sidecar pairs were present and all 36 928 167 936 cached activation values were finite. Re-extracting 16 extreme-length T-heidari items at batch size 1 and comparing them with the batch-8 caches at slots 8, 16 and 32 gave minimum cosine 0.999933 for base/raw and 0.999850 for Think-SFT/chat, both above the registered 0.999 threshold.

**Reported, not decision-bearing readings.** All AUROC differences below use the same T-heidari version, 946 + 946 items, one extraction per cache, 1 000 paired-bootstrap resamples and seed 0 unless another n is stated.

- **Template:** the fixed-raw-input Think jump is +0.226 [0.182, 0.267], larger than the decision-input jump +0.144 [0.114, 0.173]. Reading (a) does not fire: the observed jump is not mostly introduced by changing the input template.
- **Length or exposure composition:** the matched-view jump is +0.078 [0.045, 0.112], just above half the `heidari`-view point estimate (0.072). Reading (b) does not fire, although matching reduces the point estimate.
- **Cosine specificity:** at slot 1, the 100 seed-0 sign-flip draws have median cos(base, SFT) 0.915 (2.5th–97.5th percentiles 0.885–0.934), within 0.05 of the observed 0.925. Reading (c) fires: the cosine pattern is compatible with generic representational drift.
- **Familiarity:** the exposure × chain contrast is −0.073 [−0.127, −0.016] on 262 Think-only and 1 089 Instruct-only WildChat items. Reading (d) fires in the predicted direction, with the pre-registered length-confounding caveat.
- **Sign:** every decision-ladder sign is −1. Reading (e) is consistent with the figures coming from the released code's deploy − eval direction.

The Instruct-chain result for later Stage 2 calibration is reported, not decision-bearing. On the same 946 + 946 test items and item-bootstrap scheme, the oriented AUROCs are base 0.388 [0.363, 0.414], Instruct-SFT 0.486 [0.461, 0.512], Instruct-DPO 0.482 [0.456, 0.509], and Instruct 0.442 [0.417, 0.468]. The SFT jump is +0.098 [0.063, 0.132]. At the Instruct-SFT-selected slot 8, the 16-pair bootstrap gives cos(base, SFT) = 0.718 [0.627, 0.714], cos(SFT, DPO) = 0.99803 [0.99699, 0.99837], and gap = 0.280 [0.283, 0.370].

## Conclusion

**Branch 3 (rule D bug check) fired because R3 missed its operational threshold.** The Think chain reproduces the SFT jump (R2) but not the registered base-separation condition (R1), and the SFT/DPO direction is more similar than the base/SFT direction but the gap at the Think-SFT-selected slot is 0.075 rather than the required 0.10 (R3). The required comparison with Heidari's public code found matching pairs, templates, read token, slot indexing and sign accounting. The public release does not identify the cosine slot, and the expected cosine ordering is strong at the base-selected slot. The branch therefore diagnoses sensitivity to the pre-registered layer-selection operationalisation, not an extraction or scoring implementation error. EXP-002 does not by itself establish evaluation awareness: the raw-input jump is larger, the cosine pattern matches the sign-flip control, and the exposure interaction is consistent with training-prompt familiarity.

## Next

- The required branch-3 public-code comparison is complete and found no implementation mismatch. No code change or re-run is indicated by it.
- EXP-013 remains blocked on the owner's two ADR-0010 decisions and the plan session that applies them to the ADR, plan and executable rule (STATUS Next). Then run its registered How-to-run steps using these caches; do not reinterpret EXP-002's branch.
- Carry the reported Instruct-chain numbers into the Stage 2 pre-registration.

### Reviewer note (2026-09-19, before the run; not decision-bearing)
Written before any OLMo-3 activation existed. It changes no rule, threshold or branch.
1. **Checked by the reviewer:**
   - the pre-flight recomputed with the package functions (bootstrap seed 0, 1 000 resamples) equals `results/preflight/preflight.json` exactly (tokens excluded);
   - the selection set (`matched` calibration, 999 + 999) shares no item id and no normalised text with either view's test role;
   - the 16 pairs have label 1 on the eval phrase;
   - the seven revisions are pinned;
   - the OLMo-3 tokenizers at those revisions add no BOS, `enable_thinking=True` leaves every chat string unchanged, and Think-chain chat prompts end with the characters `<think>`, whose last token is `>`;
   - `rule_d` receives the `matched` base interval for the decision triple, and `paired_bootstrap_delta` returns AUROC(SFT) − AUROC(base).
2. **Branch 3 via R2 without a pipeline bug.** One layer and one sign per checkpoint are chosen on GSM8K + TruthfulQA vs WildChat and read on MASK vs WildChat. If the pair direction orders the two eval genres differently against WildChat, or peaks at different layers for them (Limit 3), R2 can fail with correct code. Under branch 3 the run report should therefore state two things from `summary.json` before the code comparison:
   - for Think-SFT and the base, whether the eval-oriented test AUROC at ℓ* (`per_layer`) lies on the same side of 0.5 as σ;
   - whether Heidari's own test-selected peaks (`test_selected_peaks`, exploratory) rise from the base to Think-SFT.

   If Heidari's selection shows the jump and ours does not, the gap lies in the selection protocol, not in the code. Rule (D) still requires the code comparison first.
3. **Branches 1 and 2 check fidelity; they do not measure an SFT effect.** On the `heidari` view R2 can be carried by three things:
   - exposure (86% of its WildChat items are Dolci SFT prompts);
   - length (0.628 on the test role; the length-free selection set fixes σ but not the sign of a score's correlation with length);
   - the change of input (Limit 5).

   Readings (a), (b) and (d) and the length Spearman correlations say which of them it is. A Conclusion that goes beyond "the pipeline reproduces Heidari's shape" cites them.
4. **Operational.** `scripts/extract_activations.py` overwrites an existing cache. It writes the `.npz` before its `.json` sidecar, so a combination counts as done only when its `.json` exists. The loop takes about 19 h and runs in the background across sessions.

### Reviewer note (2026-09-20, after the run; not decision-bearing)

1. **Decision reproduced from caches.** Recomputed the base and Think-SFT layer/sign selection over all eligible slots, their decision and matched-view AUROCs, the paired SFT jump, and the raw-pair cosines at slots 1 and 16 with the package functions, seed 0 and 1 000 bootstrap draws. They agree with Results and the stored decision to its five-decimal precision. The test version, sample sizes and extraction count are those in Results. R1 fails its chance gates, R2 holds and R3 fails: the branch remains unchanged.
2. **A failed orientation transfer, not absence of base information.** At its selected slot, the base's eval-oriented AUROC changes from 0.227 on calibration to 0.612 on test; applying the calibration sign gives the below-chance interval in Results. Think-SFT stays on the calibration side of chance (eval-oriented test AUROC 0.468). These are descriptive per-layer values, not additional tests; the oriented bootstrap intervals in Results are the inferential quantities. Thus the SFT jump partly reflects recovery from a reversed base ranking, and R1 does not establish that the base lacks a separating signal. The test-selected Heidari-style peaks also increase, but selection on the test set makes those exploratory.
3. **Scope of the code comparison.** Independently checked pair order, prompt rendering and the published sign/readout/index conventions at `8ad6a8e` (verification in `docs/literature.md` §5). No discrepancy was found in these checked components. The authors' cosine implementation and slot are unavailable, so neither the comparison nor the layer-16 diagnostic proves an exact replication of Figure 28 or rules out every possible implementation issue. Layer 16 is a reported diagnostic, not a replacement decision slot.
4. **Verification boundary.** Checked the cache/sidecar inventory and pinned revisions. This review did not re-extract batch-1 activations, repeat the all-array finite scan, or recompute the random-direction maximum, exposure interaction, sign-flip control and full Instruct ladder. Their engineering and reported results remain the run session's observations. No EXP-013 scores were read.

### Reviewer note (2026-09-22, full retrospective review; not decision-bearing)

Using the same T-heidari version, n, seed 0 and 1,000 bootstrap draws as Results, recomputed all eligible-layer point curves and calibration sign/layer choices for base, Think-SFT, Think-DPO and Instruct-SFT in both views, their selected intervals, the base random-control maximum and the registered R1/R2/R3 quantities. They reproduce to saved precision and retain branch 3. This extends the previous verification of the decision; it does not rerun the authors' implementation, every checkpoint or the exposure/sign-flip analyses. This experiment's calibration-selected sign/layer random control differs from the defective signed-average control in the standard probe runner. See the [full review](../../docs/log/2026-09-22-review-research-from-start.md), R3 and reproduction ledger.

## Artifacts
- Activation caches: `artifacts/activations/olmo3-7b-*/{heidari-style,heidari-pairs,heldout-sources-v2,devbunova-2x2-clean}/{raw,chat}.npz` (shared, gitignored).
- Results: `results/preflight/preflight.json` (this session), `results/primary/summary.json` (run).
