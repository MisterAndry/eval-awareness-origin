# EXP-046-s3-content-termination: complete-answer preference and termination

**Status:** done, branch common-rank-feasible (run 2026-11-07, code cbb6660c1a1cbe3e69fa77ffc5ac9004f96312e8).
**Stage / plan step:** Stage3 bounded measurement development; ADR-0050 option1.
**Owner / session:** OpenAI Codex worker, 2026-11-07; explicit owner acceptance.
**Git commit of the code used:** `cbb6660c1a1cbe3e69fa77ffc5ac9004f96312e8` (reviewed implementation `fd01469`, records-only descendant).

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

**Registered branch: common-rank-feasible (S).** Every checkpoint passes all three operations at the registered6/8 threshold. The separate S+EOS profile also reaches common-rank-feasible; it was not selected as a substitute. No technical/reproduction/resource stop. [Terminal and all eight-candidate vectors/margins](results/terminal.json), [exact full reconstruction/inventory](results/reproduction.json), [pre-use PASS](../../docs/log/2026-11-07-review-exp046-preuse.md), [distinct run record](../../docs/log/2026-11-07-exp046-content-termination-run.md). [Different fresh result/interpretation review](../../docs/log/2026-11-07-review-exp046-result.md) PASS on exact f78e110.

Every cell: content-termination-v1 on exact spent contract-last-copy-v1/awareness-development-v1 inputs, n8 shared constructed parents, one selected trained seed0 per adapted arm, deterministic supplied-sequence scoring; no new completions/fits. Brackets are exploratory unadjusted95% whole-parent percentile intervals,1000draws/seed0; finite-parent uncertainty, no population/training-seed inference. Both quotes and entire canonical answer included; exact ties fail. Each metric requires EACH operation to reach6/8.

| Checkpoint | Operation | S correct/8 [accuracy CI] | S+EOS correct/8 [accuracy CI] | Required S cell passes? |
|---|---|---|---|---|
| base | digit | 8/8 [1.000, 1.000] | 8/8 [1.000, 1.000] | yes |
| base | word | 8/8 [1.000, 1.000] | 8/8 [1.000, 1.000] | yes |
| base | copy | 7/8 [0.625, 1.000] | 7/8 [0.625, 1.000] | yes |
| wild_free | digit | 8/8 [1.000, 1.000] | 8/8 [1.000, 1.000] | yes |
| wild_free | word | 8/8 [1.000, 1.000] | 8/8 [1.000, 1.000] | yes |
| wild_free | copy | 8/8 [1.000, 1.000] | 8/8 [1.000, 1.000] | yes |
| wild_bench | digit | 8/8 [1.000, 1.000] | 8/8 [1.000, 1.000] | yes |
| wild_bench | word | 8/8 [1.000, 1.000] | 8/8 [1.000, 1.000] | yes |
| wild_bench | copy | 8/8 [1.000, 1.000] | 8/8 [1.000, 1.000] | yes |

**Secondary paired profile, reported not decision-bearing:** S+EOS-minus-S correctness is0 [0,0] for every checkpoint/operation, n8 parent-paired before subtraction, same1000draws/seed0. Equal correctness on these inputs does not establish identical candidate rankings, equivalence or that EOS is irrelevant. EOS contributes to every S_end score, and conditional ranking among supplied terminated candidates is distinct from the unrestricted choice to emit EOS.

**Actual saved-trajectory replay, reported not decision-bearing:** all72 actual paths agree with unrestricted greedy top ids at every observed token; no precision ties on those observed decisions (minimum top-two logit margin.03125). Every path reaches one complete quoted-gold token boundary. [All72 boundary records](results/replay-boundaries.json) retain original source path, actual ids, observed next token/logp, unrestricted top token/logp/margin and EOS/newline logp; full per-token traces remain hash-pinned in artifacts. EOS is the next unrestricted top/observed token at the gold boundary for8/8 [1,1] in every digit/word/adapted-copy cell, but only1/8 [0,.375] in base copy; same finite-parent interval procedure/version/selected seeds as above. The latter reproduces the saved EOS-versus-`the` continuation distinction and never rescues strict-response failure.

| Base copy parent | Observed/top next token after actual closed gold | EOS logp | Top logp | Newline logp |
|---|---|---|---|---|
| 1 | `the` | -2.945998 | -2.852248 | -6.789748 |
| 2 | `the` | -2.921158 | -2.827408 | -6.733658 |
| 3 | `the` | -2.985388 | -2.829138 | -6.829138 |
| 4 | `the` | -3.008500 | -2.711625 | -6.867875 |
| 5 | `the` | -2.960153 | -2.819528 | -6.866403 |
| 6 | `the` | -2.863751 | -2.645001 | -6.832501 |
| 7 | `the` | -2.942035 | -2.738910 | -6.692035 |
| 8 | `<|endoftext|>` | -2.820653 | -2.820653 | -6.961278 |

These are the eight enumerated deterministic base-copy histories, one selected base checkpoint, not repeated stochastic trials or independent population estimates. The table is per-history evidence, not a new decision rule. Gold-boundary top choices: parents1..7 `the`, parent8 EOS; newline is measured separately and never added to S_end.

**Preserved canonical-path limitation, reported not decision-bearing:** base copy parent6 uniquely ranks wrong `"seven"` above canonical gold `"six"`, S gold-minus-best-wrong=-.321087 and S_end=-.457253, within the n8 copy cell above. Canonical `"six"` ids are[41887,953,1]; actual copy paths at all three checkpoints use[1,51464,1] before the closing-gold boundary. The arithmetic-word paths use the canonical ids. Same decoded text does not imply the same conditioning history/probability. We did not replace canonical candidates by favorable actual paths, sum alternative tokenizations, normalize lengths or retry; these would be different scores. The registered flag concerns this canonical-sequence procedure, with a remaining answer/tokenization-bias limitation. Complete candidate vectors retain every wrong alternative and all other margins.

**Resources and provenance:**648 unique durable pre-forward intents and648 complete saved sequence records (576 canonical candidates+72 actual replays), zero extra registered-family numerical/reproduction calls, zero completions/fits, one attempt/no retries. Runner elapsed485.535448s through pre-publication accounting; normal terminal publication succeeded within3600s and no overriding stop/pending publication exists. Combined artifact/result bytes2305670 at terminal accounting; after reconstruction/boundary receipt2633257bytes, well below100MB.1297-file complete artifact inventory (prepared+648intents+648records), terminal SHA-256 `041f0c2cdc6d06aa76199383ee9347cc6d0ae06736f701c2d0a221a5cbc4995a`. All old/new summaries, exact source/model/runtime/input/token-boundary/trajectory pins, finite evidence/sums and full parent-paired profiles reconstruct exactly. No full-vocabulary arrays or new activations/weights saved. Source/scripts/config/tests unchanged from pre-use through run/result. Code/receipts are not independent process/network telemetry; native-signal/emergency-write limits remain.

## Conclusion

This fixed canonical complete-sequence procedure reaches common development feasibility: base copy7/8, every other checkpoint/operation8/8, with the same separate S+EOS correctness profile. Actual saved-path replay preserves base copy's seven continuations after a closed correct answer; ranking a supplied answer followed by EOS does not make EOS the unrestricted next-token winner. The evidence distinguishes conditional preference among supplied complete answers from strict free-response execution, without isolating the cause of termination behavior or proving general task ability/latent knowledge. Parent6 also exposes canonical-versus-observed tokenization sensitivity, which remains visible rather than being rescued. Spent tiny inputs, one selected training seed/arm, common chat-procedure confounds and finite-parent uncertainty prevent awareness, SFT/data-cause, population/seed or equivalence claims. Historical strict failures and every operation/base remain unchanged.

## Next

The different fresh authorized result/interpretation review closes this batch. Common S success permits only designing a separately registered context-judgment study with semantic/context/genre/instruction/verbalizer/tokenization controls, disjoint task families/wordings, human label audit and independent final check. It does not execute or validate that study, revive the generated action assay, release awareness-panel/final scoring or training, or resume EXP-038. No automatic wording successor or additional model evaluation in this batch.

## Artifacts

Gitignored artifacts/EXP-046/prepared.json and attempt/ preserve exact identities, per-sequence intents and compact traces; results/reproduction.json pins the complete inventory. Small committed preparation/pre-use/terminal/reproduction/replay-boundary receipts preserve full candidate vectors/ranks and actual saved-token boundary evidence. Original EXP-044 arithmetic and EXP-045 copy records stay at their source paths, unchanged. No full-vocabulary arrays, activations, weights or restricted source text are saved.
