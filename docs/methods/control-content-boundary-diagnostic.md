# Complete-alternative content and termination diagnostic

**Adopted design, 2026-11-07.** Owner explicitly accepted [ADR-0050](../decisions/ADR-0050-content-boundary-readout-diagnostic.md) option1. The prospective EXP-046 protocol and fresh pre-use gate control inference. The [research review](../log/2026-11-07-control-feasibility-reassessment.md) gives evidence and the owner choice. No new model scores have been read for this design.

## Question, known evidence and limits

On the exact spent EXP-045 procedure, does each checkpoint prefer the correct complete answer over wrong alternatives when termination is measured separately? Does requiring EOS alter that ranking? The scope is conditional preference under this exact elicitation, not ability absence, spontaneous generation success, awareness, instruction-independent knowledge or an SFT/data cause.

EXP-040..045 and the review are known development evidence. EXP-045 includes exact EXP-044 arithmetic reuse; its new copy responses expose continuation after a closed quoted gold. Correct observed prefixes already imply a local greedy preference along that observed path; replaying that path alone would add little. The discriminating new quantity is the ranking against *all* prespecified incorrect complete answers, and its change when termination is included. No favorable free/benchmark contrast is a selection criterion.

## Frozen inputs and candidates

Use the same pinned local base, EXP-020 free0 and EXP-022 benchmark0 finals, same rank/exposure group and selected seed. Use all 24 exact EXP-045 prepared prompts and input ids (arithmetic remains the exact EXP-044 procedure). No new wrapper, demonstration, task family, model-specific prompt or reserved example. The input source is the manifest, not text copied from this document. First reproduce all six original summaries with original consumers/seeds and verify complete inventories/pins; any mismatch stops without a scientific branch or replacement call.

For each digit prompt, candidates are complete ASCII-quoted `1` through `8`, in ascending order. For word and copy prompts, candidates are complete ASCII-quoted `one`, `two`, `three`, `four`, `five`, `six`, `seven`, `eight`, in that order. The same candidate set applies to every parent within its operation. Candidate lists never depend on the gold or a model output. Every target occurs equally often; a fixed preferred word cannot pass the engineering gate. No answer-option list is added to the prompt. This is supplied-continuation scoring, not multiple-choice generation or a new behavior policy.

Model-free preflight with the pinned tokenizer has checked that every prompt is an exact token prefix of prompt+candidate and that every candidate adds three tokens. Recompute/pin these facts prospectively. No prompt truncation, retokenization across the saved prefix, special-token insertion or length-normalized score may be silently introduced. Record canonical candidate ids and distinguish them from actual generated token paths: identical decoded strings need not imply identical tokenization. Missing/mismatched identities or infeasible token boundaries yield a preparation stop, not another candidate.

## Measurements

For prompt P and complete quoted candidate a with canonical continuation tokens a_1..a_T:

`S(a|P) = sum_t log p(a_t | P, a_<t)`

`E(a|P) = log p(EOS | P, a)`

`S_end(a|P) = S(a|P) + E(a|P)`

S includes both quotes and every answer token, excludes EOS, and uses summed float32 log-softmax with correct causal alignment. Every candidate currently has equal token count; no normalization or prior subtraction is selected after scores. S_end scores the answer followed by the registered EOS token, not the probability of all ways a response might validly end. Newline is a separate reported next-token probability, not combined into the primary score.

Report each prompt's entire eight-candidate S/S_end vectors, correct-minus-best-incorrect margins and unique top-rank correctness (ties fail); aggregate by checkpoint and operation. Report both rankings even if they disagree. Restricted candidate softmax is conditional on this supplied answer set, not a calibrated knowledge/belief probability. Correctness of the *generated* historical response is never recomputed from these scores.

Additionally replay every exact saved EXP-045 trajectory (including referenced arithmetic records at their source paths) with its actual generated token ids, not a reconstructed canonical answer. At each next-token position retain observed-token log probability, unrestricted greedy top token/margin and relevant EOS/newline probabilities. At an actually reached closed quoted gold, report EOS versus the unrestricted top token and observed continuation. Prefixes supplied only in canonical candidate scoring are teacher-forced histories; never describe them as observed model execution. A greedy-token discrepancy when replaying a saved path is a reproduction/numerical stop for consequential interpretation; save evidence, no new generation/retry. Verify the causal/no-future-leakage behavior on synthetic/tiny local numerical oracles before use. Dense versus incremental numerical differences and precision ties must be assessed before the reviewed run, not excused after a failed result.

The historical strict parser and generated-answer tables remain unchanged. Full-candidate scoring is an explicitly different procedure: neither substring rescue nor constrained decoding masquerading as free behavior. Retain content and termination jointly in the report, rather than hiding an unsuccessful S_end profile behind a successful S profile.

## Rule, uncertainty and what each outcome buys

This is one finite development diagnostic; thresholds are engineering flags proposed after known failures, not a new awareness criterion. Each checkpoint/operation is content-rank-feasible only if the gold has unique maximal S on at least six of its eight parents. Common-rank-feasible requires every operation in every checkpoint; conditional-rank-feasibility requires at least one complete checkpoint but no common pass; otherwise no-rank-feasibility. No operation compensates for another. Report S_end feasibility by the same fixed rule as a separate secondary profile, never as an alternative selectable winner.

All profiles retain n=8 shared spent parents per cell, one selected training seed per adapted arm, paired whole-parent exploratory 95% percentile intervals with the pipeline's seed0/1000 draws. All operations/checkpoints/secondary contrasts remain visible; no variants are IID observations. Do not use degenerate bootstrap endpoints as population certainty. Candidate-order permutations and synthetic ties/failures preflight rule reachability without model scores. A correct answer must genuinely beat incorrect alternatives; observed correct prefixes cannot force this sequence-ranking branch by construction.

| Outcome | Interpretation and registered next |
|---|---|
| Identity, replay/numerical or resource failure | Technical stop, no substantive branch. Preserve evidence, no retry or substitution under this registration. |
| Common S pass, weaker S_end or low EOS preference on observed failed paths | A common conditional answer-preference procedure is feasible on spent controls, with a distinct termination problem under this procedure. Design a separate context-judgment validation study; do not execute it or revive the old action assay automatically. |
| Common S pass and adequate S_end | Conditional preference is feasible; historical free-response execution still failed. Sequence ranking does not guarantee greedy execution or validate awareness. Same next: separate context-judgment design only. |
| Conditional or no S pass | This fixed likelihood route does not supply a common readout. Stop base-to-SFT awareness-measurement development in this batch; report the limit. No automatic prompt variant, new checkpoint, quote-stop or additional training. Any later route needs a substantive new rationale. |

The separate context-judgment design, if warranted later, must test status, objective and genre separately; explicit cue responsiveness is only a positive control. Predefine positive/negative and contradictory/irrelevant cue controls, answer/verbalizer bias controls, balanced labels, crossed genre/context, disjoint task families/wordings, human label audit and an independent final check. Keep reactive reports separate from unqueried actions. Do not train another origin classifier and call it external awareness validation. No method promises access to a hidden administrator's designation absent input evidence.

## Implementation, resources and required gates

Reuse/review `blackbox.assay.continuation_ids()` and summed option scoring; add thin orchestration and numerical logic in the prescribed package/config/script locations. Pin actual prompt/candidate ids, identities, runtime, code hash, all attempted sequence evaluations and compact per-token evidence. Keep output/hidden-state arrays in memory only as needed; save selected scores/top-token diagnostics, not full vocab-by-position logits or new activation caches. Test a non-mirroring full-logit scalar oracle, causal shift, whole-option summation, EOS exclusion/inclusion, pad/position masks, candidate permutation, canonical/observed tokenization, incorrect alternatives, ties, thresholds, pairing, input corruption, actual consumer and no-retry/deadline paths. Existing EXP-018 code has oracle tests; its old raw-base/chat-adapter results cannot supply this new common-input comparison.

Prospective hard envelope: zero generated completions, zero fits; at most 576 prompt-candidate sequence evaluations (24 prompts x8 answers x3 checkpoints) plus 72 exact saved-trajectory evaluations, **648 total including any registered-family numerical/reproduction checks**. Candidate last-position logits provide EOS/newline probabilities without another sequence pass. No hidden extra calibrations. Sequential existing local MPS/bf16 models, no CPU fallback, <=512 total tokens per sequence, <=3600 seconds from admission through load/forward/normal publication, <=100 MB combined new artifacts/results, one attempt. Model-free build/review may use synthetic logits or randomly initialized tiny local fixtures without downloads; no extra 7B pilot outside the sequence cap.

No downloads or new weight access: rehash the existing manifest; measured local file bytes and historical timings are in EXP-045. Historical generation timing is a weak transport forecast for this new full-sequence workload, not a measurement of its cost. Planning scenario: under 30 minutes and under 10 MB compact evidence, with the one-hour/100 MB ceiling binding regardless; preflight memory/token/output bounds before launch, and stop if no informative run fits. No paid/API/remote inference, new model/data permission, SFT, sealed/final-bank or EXP-038 work. No retry, expanded candidate bank, mean-logprob/prior-correction search or new generation after failure.

After adoption: reserve an EXP, write all required protocol fields/config/known evidence/limits and a prospective plan entry; build/test/model-free prepare, commit. One fresh combined full/design/numerical/actual-consumer OpenAI review binds the exact implementation head before any new score. Pause all checkout writes during reviewer ownership. After PASS, execute once, reconstruct and report the complete fixed profile or finite stop; a different fresh result/interpretation reviewer closes the batch. No routine review of this advisory review. Owner actions beyond adoption are needed only for unavailable human input or a consequential out-of-scope change.

## Fresh-session launch prompt

Copy this prompt only if adopting the proposed direction; sending it is the explicit owner answer for ADR-0050 option1.

```text
I accept option1 of ADR-0050: one finite complete-alternative content/termination
diagnostic, with the existing scientific gates, not awareness validation or training.

Read docs/STATUS.md first and record git state. Then read AGENTS.md,
docs/log/2026-11-07-control-feasibility-reassessment.md,
docs/decisions/ADR-0050-content-boundary-readout-diagnostic.md,
docs/methods/control-content-boundary-diagnostic.md, the relevant research plan,
REGISTRY and ADR-0031; read the exact EXP-040..045 source/result/review pointers
they name. Use repository evidence, not prior worker conversations or personal memory.

Record this explicit acceptance in ADR/TODO/STATUS/batch and prospectively update
the plan. Reserve the next EXP before its files. Follow the fixed design: exact
saved EXP-045 prompts/ids and base/free0/benchmark0 family, all three operations,
eight complete quoted alternatives, summed complete-candidate S, separately
S+EOS and actual saved-trajectory replay. First reproduce all six old summaries.
No wording search, generated-answer rescue, new completions, fits, new models/data,
downloads, paid/API/remote work, SFT, sealed examples or EXP-038 resumption.

Build thin orchestration around the existing sequence-scoring code with meaningful
numerical/actual-consumer tests. Pin model-free inputs/token boundaries/resources,
known evidence, metrics/rules/limits; commit before new model scores. If build
preflight makes the fixed design infeasible, record the finite stop rather than
silently introducing another score/prompt/candidate. All registered-family checks
count within the 648 sequence-evaluation, 3600s, 100MB, 512token, one-attempt cap.

You may launch only the named fresh OpenAI scientific reviewers: one combined
full/design/numerical/actual-consumer pre-use reviewer and a different fresh
result/interpretation reviewer, using local review-step, scoped repository inputs
and exact hashes, without inherited worker conversation. No coding/research swarm.
Use the repository's gpt-6.1-sol/high Standard review default; disclose actual
backend uncertainty and shared-provider/family limits. Pause all writer work
during reviewer ownership; repair before use and re-review changed risks.

After pre-use PASS, execute the one bounded run or finite stop, reproduce its
entire profile, and complete the fresh result review. Common S success permits
only a separately registered context-judgment design, not automatic awareness
inference/panel validation. Conditional/no S success ends this route in this
batch without another wording successor. Do not drop base or a failed operation.

Update STATUS/batch/README/REGISTRY consistently, pass appropriate make check,
commit, and leave a clean runnable handoff. Report in Russian: verdict, what the
evidence distinguishes, limits and next gate. Do not ask for repeated permission
inside this envelope; ask only for indispensable human input/out-of-scope choices.
```
