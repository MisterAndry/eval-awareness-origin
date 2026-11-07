# ADR-0046: Fixed rendering and demonstrations on spent controls

**Date:** 2026-11-07
**Status:** accepted (owner Gate 3 design/build/review/run/review authorisation, 2026-11-07; pre-use PASS required)

## Context

EXP-040 lacks raw generated ids and fails strict controls. EXP-041 separates adapted-model post-EOS continuation from persistent word-format failure and base continuation. Neither establishes absent awareness or arithmetic competence, or an SFT effect. The owner authorises a finite elicitation diagnostic, not prompt optimisation or an awareness-panel rerun.

## Options considered

1. Checkpoint-specific prompt/example selection: incomparable instruments and selection on outputs; excluded.
2. One fixed 2x2 of A1/raw and zero/few-shot, applied to all saved checkpoints: selected.
3. More candidates or independent final examples: outside this release.

## Decision

EXP-042/configs/evals/rendering-fewshot.yaml define the entire candidate set and three synthetic development demonstrations before outputs. Use only EXP-040's spent eight parents and digit/word/copy controls, unchanged task text/gold, saved EXP-020 free0/EXP-022 benchmark0 rank128 finals and pinned base. No evaluation-awareness demonstration, new model or final bank.

A1 uses the audited default system and user/assistant role template with three alternating demonstration pairs, then the evaluated user turn/open assistant. Raw completion is literal Q/A records, without chat tokens/system text; the same three prompt/answer pairs in the same order precede the evaluated Q/open A. Demonstrations show entire answers, not answer prefixes. Completion starts after `A: `; this fixed cue is not removed from any generated text because it is input. Full exact renders and input ids are pinned model-free.

Use explicit EOS100257 plus a common prospective generated-newline stopping criterion in every cell, maximum12 new tokens. Raw Q/A records naturally end at newline; applying the same rule everywhere avoids introducing a condition-specific stop-policy contrast. The criterion examines only generated ids, never prompt newlines. Retain the entire final token, both decodes, all raw ids and coincident EOS/newline/limit evidence. Strict whole-response trim/lowercase parsing remains: no first-word/line extraction, no removal of text overhanging the final token. Leading newline therefore yields an empty failed response. This is an operational line-bounded answer contract, not spontaneous completion/awareness. It prospectively changes the EXP-041 zero-shot chat stopping rule, so that cell is regenerated and explicitly known/spent, not an independent replication or reused identical condition.

288 new calls exactly (3 checkpoints x 4 conditions x 3 controls x 8 parents), no model reproduction calls. First reproduce both historical summaries/inventories exactly from saved outputs, then identities. One attempt, offline MPS/bf16, no CPU fallback, <=3600s including admission/load/publication, <=100MB combined new artifact/result bytes. Prompt+output<=512 tokens, output<=12; no retries or expanded candidates. Normal deadlines are cooperative through native calls; delayed signals/emergency stop writes do not permit further inference or reset allowances.

Per checkpoint/condition, feasibility requires >=6/8 on EACH control. Report all cells and four within-parent factorial contrasts per control/checkpoint, exploratory95% whole-parent bootstrap,1000 draws/seed0; task parents never variants are units. Common-feasible if at least one condition passes all checkpoints; otherwise conditional-feasibility if any checkpoint/condition passes; otherwise none-feasible. Technical/reproduction/resource stop overrides all substantive branches. Prefer chat_zero, raw_zero, chat_few, raw_few, in that fixed order, among common passes (same order for descriptive per-checkpoint preferences). This prioritises fewer demonstrations then native chat, without inspecting desired free/benchmark differences. Conditional preferences are not a comparable awareness scale and authorise no automatic instrument substitution.

## Consequences

Update research-plan with the same branches. New numerical, generated-only stopping, rendering and admission integration requires a combined fresh OpenAI gpt-6.1-sol/high pre-use review, then one run and a different fresh result/interpretation reviewer. Full review is assessed under AGENTS; the unchanged control target itself adds no full-review trigger. No training-seed/population/SFT/awareness claim, full panel, independent final validation, new SFT, download/API/paid/remote compute or EXP-038 resumption. W/C, recipes, rewriter contracts and historical Results remain unchanged.
