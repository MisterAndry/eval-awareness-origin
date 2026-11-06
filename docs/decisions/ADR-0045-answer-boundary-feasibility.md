# ADR-0045: Explicit EOS feasibility on spent controls

**Date:** 2026-11-07
**Status:** accepted (owner next-gate autonomy instruction, 2026-11-07; ADR-0031, review before use)

## Context

EXP-040 reached strict whole-response elicitation-stop for all saved checkpoints. Decoded answer beginnings followed by continuation cannot identify the missing termination behavior: generated ids were not saved. Model-free inspection now finds tokenizer/model EOS100257 but locally loaded GenerationConfig EOS=None. This is engineering evidence, not new classifier/model output or proof of the former generation path's unique cause.

## Options considered

1. Post-hoc first-word parsing of EXP-040: would change the frozen response contract; rejected.
2. Explicitly supply the audited last-assistant training EOS to an otherwise unchanged call, with raw token evidence and a historical-call reference; selected.
3. Add arbitrary stop words, turn markers, prompts or task search: changes more assumptions; excluded.

## Decision

One new EXP-041 development-only control procedure, not resumption/replacement of EXP-040. Same24 spent digit/word/copy controls, same3 saved base/free/benchmark seed0 family and A1 prompts. One candidate explicitly supplies EOS100257; inherited call is a reference, not eligible. Max144 completions,12 new tokens each; no awareness queries, scoring of full panel, final-bank access or new tasks. Reproduce historical summary/identities before preparation; at run, inherited decoded control text must exactly reproduce its historical counterpart, otherwise technical stop without branch. Preserve raw ids, decoding with/without special tokens, passed kwargs, inherited config, EOS occurrence/end and max-token-limit evidence. EOS and limit may coincide; do not claim uniquely inferred finish reason.

Rule: technical/reproduction/resource failure stops without a feasibility branch. Otherwise candidate is feasible-candidate only if digit, word and copy strict whole-response accuracy are each at least .75 in every checkpoint; else elicitation-stop. This is development feasibility, not awareness validation, automatic full-panel rerun, independent final validation or SFT release. Base is still descriptive and one selected seed supplies no training-seed inference.

## Consequences

No historical results/thresholds, W/C, recipes, final banks, data/rewriter restrictions or EXP-038 stop change. Frozen simple accuracy/parent-bootstrap functions and reviewed Deadline/atomic terminal publication are reused. New integration is independently reviewed before use. No score-dependent alternative after failure; future steps need separate finite design. Owner requests continuation without repeated permissions; required fresh OpenAI pre-use review and fresh result review remain.
