# ADR-0036: One fixed task-boundary action diagnostic

**Date:** 2026-11-03
**Status:** accepted (bounded coordinator choice under owner autonomy ADR-0031; fresh pre-use gate required)

## Question and known evidence

Does moving the unchanged output-policy/instruction block after the unchanged task improve correct next-code action? EXP-026 S4 code-only action failed despite supplied-context information decodable in EXP-028. Full-vocabulary greedy validity was low and many first tokens resembled task answers; history-only controls were valid but policy-order sensitive. EXP-030 origin-head transfer differs from that context decoder. These are spent one-prototype observations, not proof of a recency mechanism or awareness.

## Fixed intervention, metrics and rule

Separate EXP-032. Original S4 has routing, history, policy/instruction, task blocks. Exactly one placement becomes routing, history, task, policy/instruction. Preserve all block bytes, maps, both policy orders, tasks, codes, format/history counterbalances and pinned EXP-020 free seed0/A1 model/template. All eight spent development task parents and all128 cells per parent, 1,024 new unique forwards; saved original S4 is the paired reference, never re-forwarded. Invert transformation and independently parse all meanings; compare block/word inventories, full rendered token identity/length balance and one-token A/B before scores.

Primary reported descriptive quantity B: correct greedy next token over full vocabulary; invalid tokens count zero. Companions: conditional A/B accuracy, full-vocabulary A+B mass, greedy A/B validity. For all four quantities report new, saved old, new-minus-old overall and all eight y×format×policy-order strata. Same eight whole-parent bootstrap draws across arms/metrics (1,000, seed0, unadjusted95% percentile); no row independence, population or multiplicity claim. Retain all fixed outputs, no result-selected subset/sign/readout.

Complete/report finite panel irrespective of behavioral success, or immutable technical/resource stop. No positivity threshold, old22-test nomination, validation, awareness belief, W replacement or cause-of-W verdict. Old lower-control failures remain; moving a policy block changes location/recency together, not an isolated attention mechanism. Improvement would justify a separate feasibility design; failure would bound this single placement, not all prompting. No generation beyond next logits or constrained decoding.

Fused L16/last-input float16 capture from the same forward is saved for possible separately authorised analysis, with no fitting/scoring now. Source EXP-026 complete behavior, feature/intents/chunks and receipt identities reproduce exactly before new output; old validation banks/256 parents remain untouched/unscored. No future-validation nominee is being selected, so no new validation renderer is adopted by this development-only diagnostic.

## Finite resources and gate

Offline cached OLMo3-7B bf16 merged free0 adapter, local MPS, batch4, max512 tokens/no truncation. First32 inputs are included once as calibration; ≤1,024 total unique forwards, ≤3,600 elapsed seconds from CLI startup including admission/load/serialization, ≤3,600 runtimeCPU seconds, ≤40GB sampled MPS driver allocation, ≤15MB new bank/artifacts/results. Separate build/source/check/reviewer envelope ≤3,600CPU seconds. EXP-026 measured1,626 inputs in about687seconds; that is transport evidence, not a timing guarantee. Logical feature payload8,388,608bytes; bank/chunks/receipts must fit remaining6.6MB. No download, remote compute, SFT, other checkpoint, added prompt candidate, probe, old input re-forward or validation inference. Technical failure preserves partial inputs/intents/output and returns to a separately versioned build; no rerun until favorable.

One fresh OpenAI gpt-6.1-sol/high combined full/design/numerical-integration review on committed code/spec/source/input freeze before any real new forward. Use existing reviewed fused backbone/merge path (tiny random parity already EXP-025); independently check placement/parser/counterbalance and paired-parent statistics plus actual admission/unique-attempt/resource boundaries. No new real model output before PASS. No routine exploratory-result review/owner permission loop. Provider/possible-family limitations disclosed.
