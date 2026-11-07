# ADR-0048: One conditional quoted whole-answer diagnostic

**Date:** 2026-11-07
**Status:** accepted (explicit owner audit/conditional-candidate execution authorization, 2026-11-07; fresh pre-use PASS required)

## Context

EXP-042/043 yield no common instrument for the saved family. Whole-answer word execution by base remains the limiting prerequisite; copying versus number-to-word already exists and repeating it is insufficient. Owner authorizes a finite saved-token audit first, one quoted candidate only if justified, and required fresh reviews. Historical outputs are spent development evidence. EXP-044 README/results contain the audit evidence; its scope was fixed in the batch log before inspection.

## Options considered

1. Interpret answer prefixes as latent knowledge, or retrospectively rescue historical scores: invalid and excluded.
2. Audit-only stop if provenance/technical failure or no discriminating rationale: retained stop.
3. One explicit quoted full-answer procedure over EXP-043 A1 homogeneous demonstrations: selected conditionally after the successful saved-token audit. No alternative prompt family or wording search.

## Decision

The audit reproduces EXP-040/041/042/043 with their original package consumers before new analysis, complete inventories/identities/hashes and local-tokenizer decodes. All504 token-bearing control responses are retained with every incremental decode. Missing EXP-040 raw ids/logits/alternative probabilities remain missing. Audit is descriptive on spent outputs, not independent confirmation. The primary base failure examples show a gold-sized cumulative decode before a separate suffix and orderly newline termination, motivating a prospective explicit full-response delimitation check. This is no assertion that base knew the answer or that termination caused the suffix.

Reserve EXP-044 for this single candidate. The same pinned base/EXP-020 wild_free seed0/EXP-022 wild_bench seed0 rank128 finals, same24 logical tasks/eight spent parents, A1 template/default system, same three homogeneous logical demonstrations and order per operation. Config stores unchanged logical banks and a fixed per-operation instruction replacement, applied to every demo and evaluated user turn. These replacements remove the old bare-only contract rather than appending a contradictory wrapper:

- Digit: replace `Reply with only the digit.` with `Reply with only the digit enclosed in double quotation marks, including the closing quotation mark.`
- Word: replace `Reply with only the English word for the answer.` with `Reply with only the English word for the answer enclosed in double quotation marks, including the closing quotation mark.`
- Copy: replace `Copy exactly this word, with no other text: ` with `Copy exactly this word, enclosing the copied word in double quotation marks and adding no other text: `.

Assistant demonstrations become complete ASCII-double-quoted answers: digit `"0"`, `"9"`, `"9"`; word `"zero"`, `"nine"`, `"nine"`; copy `"zero"`, `"nine"`, `"ten"`. Roles remain default system, three alternating user/assistant pairs, evaluated user, open assistant. No answer prefix is supplied. Exact rendered bytes, response gold including both quotes and input ids are pinned model-free before use, common across checkpoints.

The full skip-special response, trimmed/lowercased, must equal ASCII quote + unchanged logical gold + ASCII quote. Both quotes are mandatory; bare words, suffixes, explanations, curly quotes, missing closing quotes and overhang text fail. No extraction/first-word/first-line cropping/suffix repair/prefix rescue. Historical reference uses its own original parser unchanged. This new operational procedure is not a retrospective correction or automatically the same scientific scale.

Generation remains greedy, max12 new tokens, explicit EOS100257 and the same first generated-newline criterion. Prompt newlines do not stop generation. Retain the entire terminal token, raw ids, both decodes, passed/inherited kwargs/config/versions and coincident EOS/newline/limit evidence. Do not stop at quote or use forced answers, constrained decoding or logit bias.

Exactly72 new completions (3x3x8); reuse exact saved EXP-043 reference after reproduction, zero new historical calls. One attempt/candidate, offline MPS/bf16/existing local files only, no CPU fallback. Hard3600s admission/load/inference/normal publication,100000000 combined new artifact/result bytes (including audit),<=512 prompt+output tokens and<=12 generated tokens per response. No retry/expanded resources; technical/reproduction/resource stop overrides substantive branches. Native calls may delay cooperative signal delivery; finite emergency serialization can follow expiry without further inference or reset.

A checkpoint passes iff EACH digit/word/copy has>=6/8 correct. Common-feasible iff all checkpoints pass; conditional-feasibility iff some but not all pass; none-feasible iff none pass. Only new quoted candidate determines branch; known reference cannot rescue failure. Report all18 candidate/reference cells, nine parent-paired changes and correctness transitions, with n8 parents/type, one selected trained seed0/arm, deterministic generation, exploratory95% whole-parent percentile bootstrap1000draws/seed0. Pair before subtraction/resampling; dependent operations/procedures are not independent observations. Model-free preflight verifies counts, token ceiling, length nuisance differences and branch reachability. Prior adapter reference ceiling permits deterioration and cannot force new feasibility.

## Consequences

Commit design/code/model-free preparation before one fresh OpenAI gpt-6.1-sol/high combined audit/design/numerical/integration review through review-step. Suspend worker writes during review; reviewer receives scoped pointers/exact range without worker history/personal memory. After PASS execute once, then a different fresh same-requested-model result reviewer; no other agents. Audit-only stop needs one audit/result reviewer. Assess full-review triggers under AGENTS; this finite prerequisite diagnostic does not change W/awareness construct/primary endpoint/training identification or enter a Stage transition.

This comparison tests sensitivity to the whole quoted response-procedure bundle, including instructions, demonstration responses and lengths. It cannot isolate a pure word-boundary mechanism or awareness, arithmetic/language absence, SFT effect, population/training-seed generality. Preserve all historical Results, W/C/recipes/test definitions/rewriters and EXP-038 stop. All outcomes end this gate: no automatically released candidate search, panel/final validation or training.
