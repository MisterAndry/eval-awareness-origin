# ADR-0047: One task-homogeneous demonstration replacement

**Date:** 2026-11-07
**Status:** accepted (owner next-gate execution without repeated permissions, 2026-11-07; ADR-0031, fresh pre-use review required)

## Context

EXP-042 found no common instrument. Mixed three-example A1 chat was feasible on the two adapted seed0 checkpoints, while base failed each control; raw Q/A failed word/copy everywhere. This is known/spent development evidence, not awareness/SFT evidence. Owner now instructs executing the next gate autonomously with available context. Preserve scientific scope: do not remove base or substitute a new construct to obtain a favorable contrast.

## Options considered

1. Drop base and move to awareness-panel scoring: changes the comparison before solving measurement validity; not selected or released.
2. Search many wording/rendering variants: not a discriminating finite diagnostic; excluded.
3. Replace mixed demonstrations by one prospectively fixed task-homogeneous scheme in unchanged A1 chat: selected. No new raw/wording/stop/parser candidate.

## Decision

Reserve EXP-043 for one development-only replacement. Each evaluated digit/word/copy control receives three demonstrations of its own declared operation, in the fixed config order; all checkpoints receive identical prompts for a given task. This removes cross-operation switching while keeping demonstration count, role structure, evaluated task wording/gold, EOS/newline boundary, output cap and parser unchanged. The bank content, answer frequencies and prompt lengths also change; therefore the comparison identifies this bank-replacement bundle, not a pure causal effect of task homogeneity or a demonstration interference mechanism.

Nine synthetic demonstrations (three per operation) are explicitly spent development material frozen in configs/evals/homogeneous-demos.yaml before any outputs. Arithmetic demonstrations answer0/9 and never copy scored tasks1..8; copy examples are zero/nine/ten. No reserved final example, evaluation-awareness answer, external data or scientific rewriter is used. Base/free0/benchmark0 identities/rank/exposure remain inherited from EXP-040/041/042; no model-specific bank or prompt.

Reproduce saved EXP-040/041/042 summaries and inventories before any new quantity. Reuse the72 exact EXP-042/chat_few records as known reference, with their raw tokens/identities and measured runtime versions checked; no new historical model calls. New outputs72 (3 checkpoints x24 controls), one unique attempt; at most12 generated tokens and512 prompt+output tokens, explicit EOS100257 or first generated newline, entire final token retained, whole skip-special `.strip().lower()` equality. Raw ids/both decodes/kwargs/config/versions/termination bits/intents preserved. No first-word/line extraction or new stopping behavior.

The sole new candidate passes a checkpoint only if EACH control reaches6/8; digit cannot compensate word/copy. Common-feasible if all three checkpoints pass; conditional-feasibility if at least one but not all pass; otherwise none-feasible. Technical/reproduction/resource stop overrides any substantive branch. The old mixed reference is not an eligible alternative in this experiment. Exactly one new candidate means no score-dependent tie-break or format substitution: only a common pass can freeze this scheme for later design, and no outcome releases an awareness panel/final validation/training. Report both complete profiles, per-control paired homogeneous-minus-mixed deltas, n8 common parents, exploratory95% percentile parent bootstrap1000draws/seed0, one selected trained seed0 per arm; no dependent-variant IID, population or training-seed claims.

Finite new envelope: existing local weights/adapters only, offline sequential MPS/bf16,72 model completions inclusive of reproduction calls (zero new reference calls),3600s total from admission through normal publication,100MB combined new artifact/result bytes. Forecast<=10minutes/<2MB from prior measured runs. No CPU fallback, download, paid/API/remote compute, SFT or retry; delayed native-call signal delivery and emergency receipt limitations remain disclosed. All branches stop this batch; no within-batch candidate expansion after failure.

## Consequences

Update research-plan with the same branches; implement/test/admit/pin and commit before a fresh combined design/numerical/generation integration review via review-step, requested OpenAI gpt-6.1-sol/high. A different fresh reviewer checks results/interpretation after the one run or stop. No other agents. Assess full-review triggers under AGENTS; this unchanged control target does not automatically repeat EXP-040's full gate. Old W/C/Results/recipes/test definitions/rewriter contracts and EXP-038 stop remain unchanged. Passing is demonstration-conditional response capacity only; base failure is not absent awareness/arithmetic competence, and adapter success cannot establish induction from base.
