# EXP-046-s3-content-termination: complete-answer preference and termination

**Status:** planned. Pre-registered 2026-11-07.
**Stage / plan step:** Stage3 bounded measurement development; ADR-0050 option1.
**Owner / session:** OpenAI Codex worker, 2026-11-07; explicit owner acceptance.
**Git commit of the code used:** pending (fill at run).

## Question

Does complete-answer conditional preference succeed on the exact spent EXP-045 procedure when termination is measured separately, across every saved checkpoint and operation?

## What is already known

All EXP-040..045 results and their independent reviews are spent development evidence. [Research-direction review](../../docs/log/2026-11-07-control-feasibility-reassessment.md) reconstructs their causes/limits; no new awareness endpoint is validated. Original strict generated-response tables and intervals remain in those READMEs, not rescored here. EXP-040 all strict controls0/8; EXP-041 explicit EOS repairs adapted digit/copy, word remains free3/8/benchmark0/8 and base all0/8. EXP-042 raw word/copy remain0/8; mixed chat_few base digit/word5/8, copy4/8; adapted all8/8. EXP-043 homogeneous base digit8/8, word5/8, copy6/8; EXP-044 quoted base digit/word8/8, copy0/8; EXP-045 retains exact arithmetic8/8, new base copy1/8. All adapted EXP-043..045 operations8/8. These are n8 spent awareness-development-v1 parents/cell, one selected seed0 per adapted arm, deterministic generation; original exploratory95% whole-parent bootstrap1000/seed0 intervals/test versions and source/review pointers belong to [EXP-040](../EXP-040-s3-awareness-development/README.md), [041](../EXP-041-s3-answer-boundary/README.md), [042](../EXP-042-s3-rendering-fewshot/README.md), [043](../EXP-043-s3-homogeneous-demos/README.md), [044](../EXP-044-s3-quoted-answer/README.md), [045](../EXP-045-s3-contract-last-copy/README.md).

EXP-045 base copy parents1..7 reach the closed quoted gold then continue; parent8 terminates on EOS. Such correct greedy prefixes already imply local preference along observed paths, not preference of the complete correct candidate over every wrong candidate. EXP-040 raw ids remain unavailable; none are regenerated. EXP-018 raw-base/chat-adapter results cannot supply this common-input comparison. This design was chosen after these failures; no EXP-046 model scores are known before registration.

## Hypothesis

Complete-answer preference may be feasible while free-response termination remains unreliable. The alternative is conditional/no common preference; no desired base-to-SFT direction selects a score, candidate or prompt.

## Design

[Accepted method](../../docs/methods/control-content-boundary-diagnostic.md), [config](../../configs/evals/content-termination.yaml). Exact saved24 EXP-045 prompt bytes/input ids, all eight parents1..8 of digit/word/copy; same A1 template/system/roles/demos, no added option list or new rendering. Same pinned base/EXP-020 free0/EXP-022 benchmark0 rank128 finals and exposure family, selected training seed0. Reproduce all six original summaries first through original consumers/seeds, complete inventories/terminal/preparation/config/model/runtime pins; mismatch stops, never fills missing evidence by a call. Prospective manifest pins every prompt, canonical candidate id, saved trajectory path/hash/actual ids/closed-gold boundary, all model identities and runtime versions.

Eight complete ASCII-quoted alternatives: digit1..8, word/copy one..eight, ascending. Candidate lists depend only on operation. Canonical token prefix must equal saved input ids exactly, each complete answer must add exactly3tokens; all prompts+continuations<=512. No special-token insertion, truncation, retokenization across saved prefix, length normalization, prior correction, candidate bias fit or selected scoring variant. One unpadded dense causal evaluation per candidate provides all answer log probabilities and EOS/newline from its final position. Same shared selected-logit code as assay.score_options; log-softmax float32, complete sum with causal row t-1 predicting token t. The final position contributes EOS only to S_end, never S.

Replay each of72 exact saved trajectories (48 arithmetic at EXP-044 source paths,24 copy at EXP-045) with its actual ids. Retain every observed-token logp, unrestricted top token/logp/top-two margin and EOS/newline logp, including the position after the whole saved sequence. Closed-gold boundary locations are determined from actual cumulative raw decodes; canonical teacher-forced histories are never observed behavior. A replay greedy-token discrepancy is technical-stop; preserve evidence, no retry. Numerical/causal/no-future-leakage/dense-versus-incremental/precision behavior is tested on synthetic and random tiny local fixtures before use; no registered7B pilot outside648. Replay ties are exposed by top_margin; argmax uses the same first-index tie convention as greedy generation.

Order: base/free/benchmark; saved prompt order, eight candidates then actual replay per input. Every attempted forward gets a durable intent first; count includes failed evaluations. No cache-based extra calibration, new completions or fits. Complete per-prompt S/S_end vectors, gold-minus-best-wrong margins, unique-top correctness, replay evidence and paired-parent secondary profile retained.

## Metric and decision rule

Technical/identity/replay/numerical/resource failure is technical-stop with no substantive branch or retry. Otherwise common-rank-feasible requires every checkpoint/operation gold to be unique S maximum on at least6/8 parents; conditional-rank-feasibility requires at least one complete checkpoint but no common pass; otherwise no-rank-feasibility. Report S+EOS under the same rule separately, never select it as a substitute.

Only S selects the branch. No operation/checkpoint compensates for another; ties fail. Common S success permits only a separately registered context-judgment design, never awareness inference or automatic panel validation. Conditional/no S success ends this route in this batch without another wording successor. S_end feasibility, paired S_end-minus-S accuracy, all margins/vectors, canonical EOS/newline preference and actual-trajectory evidence are reported, not decision-bearing. Restricted candidate preferences are not calibrated beliefs or generation probabilities of valid termination in general.

All n8 shared spent parents per cell, one training seed0 per adapted arm; exploratory unadjusted95% whole-parent percentile1000draws/seed0, paired before subtraction; no variant IID pooling or population/seed inference. Rule reachability uses synthetic incorrect/tied/permuted profiles, EACH-operation6/8 versus5/8 and all branches. Equal3token candidates give length-only gold-versus-wrong AUC.5; target answers balanced, fixed word preference cannot pass. Prompt length does not vary by checkpoint; chat familiarity remains a confound. Model-free input counts/lengths/resources pinned in preparation.json. Historical prefixes/ceilings cannot force complete-sequence rankings against seven wrong answers.

## Limits (stated before the run)

Tiny spent constructed tasks, selected checkpoints/seeds, one common chat procedure, post-known-score development. S is conditional supplied-sequence preference, not spontaneous execution, latent knowledge, calibrated belief, awareness, ability absence/equivalence, SFT/data causation or population generality. S_end represents this EOS only, not all valid stopping events; newline stays separate. Finite degenerate bootstrap intervals are not population certainty. Dense numerical replay can stop even without substantive task failure; no post-result tolerance rescue. Old strict parsers/Results remain unchanged. No base/failed-operation exclusion, quote-stop, prefix rescue or training release. Free prompts were rewrites. Required reviews share OpenAI provider/possibly family; actual backend/effort not independently attested.

## Cost estimate

Existing local identity files17161886981bytes from EXP-045, rehashed; no download. Historical24-copy run78.15s and72-response run117.45s include three loads but are weak forecasts for full-sequence likelihood work. Forecast<30minutes/<10MB compact evidence; hard648 sequence evaluations (576 candidate+72 replay INCLUDING every registered-family check),3600s admission/load/forward/normal publication,100000000 combined new artifact/result bytes,512total tokens/sequence, one attempt. Local offline MPS/bf16 sequential loads, no CPU fallback. No full-vocabulary arrays saved; selected head rows only in memory. Native calls can delay cooperative signals; emergency receipt after expiry grants no further inference. Zero new generation/fits/download/new model/data/API/paid/remote/SFT/sealed inputs/EXP-038. Tiny random/synthetic tests add no registered-family evaluations.

## How to run

`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline --no-sync python scripts/run_content_termination.py prepare --config configs/evals/content-termination.yaml`

Commit source/config/protocol/tests/preparation before fresh combined full/design/numerical/actual-consumer pre-use PASS binding exact head in results/preuse-review.json. Then same command with run once on clean reviewed source tree with local MPS access; terminal-stop overrides terminal. Same command with reproduce reconstructs all old summaries and the entire new profile/stop without model calls and records complete inventory. A different fresh OpenAI result/interpretation reviewer closes the batch. Build infeasibility yields finite stop without a replacement score/prompt/candidate.

## Results

Pending pre-use gate. No new registered-family score.

## Conclusion

Pending one bounded run or finite stop and fresh interpretation review.

## Next

Combined full/design/numerical/actual-consumer pre-use review, then one attempt or finite stop and different fresh result review. No repeated owner permission inside the accepted envelope.

## Artifacts

Gitignored artifacts/EXP-046/prepared.json and attempt/ preserve exact identities, per-sequence intents and compact traces. Small committed preparation/pre-use/terminal/reproduction receipts bind all hashes. No full-vocabulary arrays, activations, weights or restricted source text are saved.
