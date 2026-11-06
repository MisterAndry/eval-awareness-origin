# EXP-041-s3-answer-boundary: explicit EOS control feasibility

**Status:** planned. Pre-registered 2026-11-07.
**Stage / plan step:** Stage3 bounded measurement development; ADR-0045.
**Owner / session:** OpenAI Codex worker, 2026-11-07.
**Git commit of the code used:** pending

## Question

Does supplying the audited last-assistant training EOS, with unchanged prompts and strict parser, make the spent response controls feasible and explain continuation under the historical call?

## What is already known

EXP-040 README/results supply the immutable previous outcomes: all controls0/8, one selected training seed per arm, awareness-development-v1, exploratory parent-bootstrap95%[0,0]. Qualitative examples begin plausibly then continue; they lack generated ids/finish reasons. All final banks stay untouched. Model-free metadata: pinned model/tokenizer EOS100257; locally loaded GenerationConfig.eos_token_id=None. The latter does not prove what every historical call did. Preparation logs runtime package versions and exact historical reproduction before new outputs. All controls are explicitly spent; no independent confirmation is claimed.

## Hypothesis

A missing explicit stop policy may explain continued text. The candidate may fix stopping without fixing word instruction comprehension, or may fail entirely. No awareness/SFT direction is predicted or selected.

## Design

[ADR-0045](../../docs/decisions/ADR-0045-answer-boundary-feasibility.md), [config](../../configs/evals/answer-boundary.yaml), package blackbox/boundary.py. Same pinned source config/family, same A1 input bytes, same24 controls per checkpoint,8 parents×3 controls. Three checkpoints, inherited reference then explicit_eos candidate on each;144 completions maximum, greedy≤12 new tokens. Reference output text must exactly match EXP-040, otherwise technical stop/no branch. Only candidate stopping EOS differs. Explicit token100257 is both model/tokenizer EOS and A1 final-assistant terminator; no extra stop strings or turn token. No awareness questions or other model outputs. Record generated ids, raw/skip-special decode, kwargs, generation config, EOS first position/end, max-token-limit hit. Coincident EOS/limit is retained as both evidence bits.

No held-out data: source data seed440040 (enumeration deterministic), training seed0 per trained arm, generation deterministic. Bootstrap1000/seed0, exploratory95% parent percentile intervals; paired differences first formed within eight parent IDs per control. No training-seed/population/multiplicity claims.

## Metric and decision rule

Technical/reproduction/resource failure stops without a feasibility branch. Otherwise candidate is feasible-candidate only if digit, word and copy strict whole-response accuracy are each at least .75 in every checkpoint; else elicitation-stop.

No forced choices/constrained answers/prefix rescue. Accuracy is whole decoded answer trimmed/lowercased compared with frozen gold. Eight controls per type/policy/model,6/8 passes;5/8 fails. All three control types must pass in all models. Report all reference/candidate accuracies, paired deltas, EOS/limit/continuation counts. Synthetic perfect/imperfect consumers preflight both branches. Prompts are identical across policies, so no length confound; known historical control floor does not predetermine the new candidate branch. Threshold is engineering feasibility, not validation of awareness. EOS occurrences in new inherited traces support claims about those calls, not reconstruction of missing historical token sequences.

## Limits (stated before the run)

Spent tiny arithmetic controls, selected saved seed, explicit format instructions. Correct stopping is not task competence, awareness or a training effect. Passing these controls is insufficient for status/purpose/genre queries or action validity. Word-response failure can persist after stopping is repaired. Historical strict results remain immutable even if new reference tokens reveal why text continued. No external data/permissions, new model, rewrites or final-bank access.

## Cost estimate

Local-only MPS/bf16; three sequential existing model loads. Max144 outputs×12 tokens, same source max512 tokens; preparation records24 reused prompt identities, with no download or new weights. EXP-040 completed1080 calls in1156.7s plus three loads; conservative forecast≤10minutes here, hard1800s startup/admission/inference/normal-publication deadline,100MB new artifacts (forecast<2MB). Under the previous4h/10GB ceiling even cumulatively. No CPU fallback, remote/API/paid compute or SFT. Reviewed cooperative OS signal may be delayed by native calls; emergency receipt follows a timeout and overrides any terminal. Durable intents, one unique attempt, no retry on mismatch/failure; limits do not reset. No broad parameter/prompt search.

## How to run

`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline --no-sync python scripts/run_answer_boundary.py prepare --config configs/evals/answer-boundary.yaml`

After committed independent pre-use PASS on exact code/config, run same command with `run` (local MPS may need device-sandbox escalation). Manifest/versions/files/source reproduction admitted; clean reviewed implementation required. terminal-stop.json overrides terminal.json. Result reconstruction uses package summarize with canonical source controls and registered seeds; decode saved ids using pinned tokenizer to audit text/termination, without new model outputs.

## Results

[Fresh pre-use design/integration review](../../docs/log/2026-11-07-review-exp041-preuse.md) PASS at implementation164556ff; no inference yet. Model-free preparation under results/preparation.json.

## Conclusion

Pending finite development gate.

## Next

One finite attempt after the committed pre-use PASS, then fresh OpenAI gpt-6.1-sol/high result/interpretation review. End with explicit candidate feasibility or bounded stop, no new full-panel inference/final validation/SFT in this batch. A feasible procedure still requires a separately bounded panel development and independent validation before testing untouched-user-QA training.

## Artifacts

artifacts/EXP-041/prepared.json and attempt/ store constructed control prompts, token ids, both decodes, intents and call settings. Small committed terminal/preparation/inventory receipts. Preserve EXP-040 artifacts and all historical Results.
