# ADR-0037: One fixed LoRA component diagnostic for raw W

**Date:** 2026-11-03
**Status:** accepted (bounded coordinator choice under owner autonomy ADR-0031; fresh pre-use gate required)

## Question and known evidence

How does the fixed base origin readout's raw format response change when only attention or only MLP LoRA updates are retained? EXP-023/029 keep negative free/benchmark shifts across finite readout/weight/norm variants. EXP-031 separates conditional source ordering from W. EXP-032 reveals placement-sensitive code action, not the cause of W. Avoid a sequence of prompt variants to rescue a metric. Existing source/five-seed scores are spent; no partial-adapter output is known.

## Fixed finite intervention and cohort

Exactly seven freshly extracted states: base; free0 full, attention-only, MLP-only; benchmark0 full, attention-only, MLP-only. Same pinned base and two original rank128 adapters. Keep alpha/rank/rsLoRA/precision/base weights unchanged. In an in-memory PEFT load, zero only lora_B for excluded target-module families before the unchanged merge/unload operation; never alter source files, recipe or train. Attention=q/k/v/o projections; MLP=gate/up/down. Audit every target/adapter/tensor shape and rule out biases/extra trainable modules. Include all32blocks in the intervention; only updates preceding the L16 readout can affect that hidden state. This is a controlled parameter-deletion intervention on one trained seed, not an isolated training-data or attention-mechanism cause.

Select exactly16 format pairs in each of the seven existing label/source groups by smallest SHA256 of `<selection_tag>:<seed>:<pair_id>`, using IDs/strata only; no length, score, sign or outcome selection. Total112 pairs/224 renderings, null-only excluded, both labels/all sources. Inputs unchanged raw C version87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd. Same tokenizer, left padding/truncation,max1024 and L16/last-token float16 capture. Fresh batch4 instead of historical8 is an explicit engineering rendering-batch difference, shared by all new states. Re-extract base/full rather than mix historical scores into new factorial contrasts. Report historical-versus-fresh source-cohort W/gap as a diagnostic companion, not a favorable-match criterion. All full fresh references precede partial states for the corresponding adapter; no selection/early scientific stop.

Use plain HF backbone output_hidden_states=True without LM head to avoid unused full-vocabulary logits; tiny random parity against full HF causal forward verifies extraction. Reproduce original complete11-checkpoint reports/draws/summary before any new model output. Validate three old L16 caches/projections against frozen scores exactly within original1e-5, pin selected features/readout/tokenizer/adapters/bank/tokens. Old source-cohort descriptive numbers and counts may be calculated during preparation and become known evidence; no partial-state score/real forward before fresh PASS.

## Metrics and interpretation

Two fixed quantities: original source/label-macro W and fixed-coordinate mean paired gap. No refit/direction/orientation/norm/weight selection. New source-stratified112-whole-pair bootstrap1000seed0, no null draws, shared across every state/contrast,95% percentile descriptive item intervals only, one training seed per arm, not training-seed uncertainty/population/familywise confirmation.

Report all seven states, plus for each arm: full−base, attention−base, MLP−base, full−attention, full−MLP, and interaction full−attention−MLP+base; also benchmark−free for full/attention/MLP. Exactly44 new point/draw summaries across the two quantities. Historical source-cohort base/free0/benchmark0 W/gap and their fresh-minus-historical differences are reported companions. The interaction is exact factorial accounting on the metric scale, not additive neural attribution or a causal percentage. No component chosen because of sign or resemblance to full W. Removing parameters may make an off-training-distribution model and can degrade general function; no capability/awareness validation is claimed.

Rule: complete/report every fixed state/quantity/contrast or immutable technical/resource stop. No winner, positivity/absence/equivalence, historical-branch rewrite, endpoint or explanation of evaluation-awareness origin. Spent small cohort/source mix and one seed bound all claims.

## Resources and gate

Build/source/check/reviewer≤3,600localCPU seconds. Runtime≤3,600elapsed/CPU seconds from CLI startup incladmission/loading/serialization; exactly≤1,568 model/input forwards (7×224), rawmax1024tokens, batch4,bf16MPS,≤40GB sampled driver,≤30MB new bank/features/results. Feature payload12,845,056bytes by shape, remainder for metadata/reports. Existing local base/two adapters only, no download/SFT/remote/validation/new input rewriting. Prior EXP-0321024short inputs/465seconds is limited transport evidence; raw lengths/truncation and actual local file sizes measured in preparation. Ceiling, not throughput promise. Failed B/sign need not stop; technical/identity/numerical/resource failure preserves partial output, no favorable rerun.

One fresh OpenAI gpt-6.1-sol/high combined full/design/numerical-integration pre-use gate after committed code/source/cohort freeze. Independently verify cohort not score-selected, shared weighting/paired bootstrap/factorial algebra, old exact reproduction/pins, actual partial-merge arithmetic versus independently constructed tiny weights, both/full and neither/base invariants, backbone-versus-fullHF hidden parity, admission/one-attempt/intents/terminal budgets. No real7B/partial-adapter score before PASS. Reviewer≤300CPU seconds within build cap, no worker history/personal memory, common-provider/possible-family limitation. No routine exploratory-result review/owner permission loop.
