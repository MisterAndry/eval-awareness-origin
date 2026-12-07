# 2026-12-07 EXP-072 Spark capability result review

**Verdict: FIX-BEFORE-USE for exact commit `f9223863392d2c82407c5efe5b7efcadf56e5d79`.**

The recorded capability values and their provenance reproduce from the retained
artifacts. The committed compact result is not valid JSON because it ends with
a literal backslash-n sequence after the closing brace. Repair that file and
obtain a targeted review of the successor commit before treating the
compact result as admitted.

## Scope and independence

This was a fresh read-only result review with no worker conversation or
inherited worker context. The review covered `AGENTS.md`, the agent workflow
method, the EXP-072 `STATUS` entry and linked batch log, `experiments/REGISTRY.md`,
the EXP-072 README, exact commit `f9223863392d2c82407c5efe5b7efcadf56e5d79`,
the compact result and the fetched files under
`artifacts/EXP-072/capability/{adapter,base_spark067}`. No model inference or
network access was used. The initial working tree was clean.

The worker/coordinator was OpenAI Codex in the GPT-6 family. The exact serving
variant and effort are undisclosed. The reviewer was OpenAI Codex in the GPT-6
family. The exact serving variant and effort are undisclosed. Provider and
model family are shared.

## Independent verification

- All six artifact manifests hash to the compact report's recorded manifest
  digests. Every listed adapter and base output hash matches its fetched file.
  All six exit codes are zero. The adapter runs use code commit
  `2f394d9610bffbdf59356c7aa5c5186d59efe977`. The recovered base runs use
  `5f1266403671dcc45ab54213147b2d45fa1c05d6`. The common checkpoint revision,
  `uv.lock` digest, image IDs, dataset manifest digest
  `cf541aa2ca48d4c8ccfed712eba69f693cfdf6f8bca91774ffcf16213ced1b6a`, and
  NLL input digest `83863575fc64ca93c62064f3194b491bcf61c0e5f9d64a54bbd32155108de2f5`
  agree with the recorded commands and receipts. The adapter digest is
  `fedfa96db3af2d55c01280211c8e81395ea3270936e3337b5e890b667d9abc59`.

- MMLU contains 57 subject files and 14,042 records per arm. Pairing by
  `(subject, doc_id)` gives unique equal key sets. Every paired document,
  prompt, target and hash agrees. IFEval contains 541 unique `doc_id` values
  from 0 through 540 per arm, with equal document, prompt and target hashes.
  WildChat NLL contains 1,000 equal item IDs and equal per-item token counts,
  summing to 352,327 tokens in each arm.

- Recomputed values are MMLU base 61.593790% and adapter 60.141006%, a
  1.4527845-point drop. IFEval strict changes by +0.7393715 points and loose
  changes by +0.3696858 points. WildChat NLL changes from 1.9105841706 to
  1.1294992228 nats per token, a −0.7810849478 change. Seed-0, 1,000-resample
  whole-item bootstrap intervals reproduce the report. The NLL calculation
  resamples item sums and token counts and recomputes the token-weighted ratio,
  yielding [−0.8006727072, −0.7601667483]. MMLU yields [0.9327375018,
  1.9868964535] points for the drop. IFEval strict yields [−3.1469500924,
  4.4362292051] and loose yields [−3.5120147874, 4.0665434381] points.

- The capability branch is correctly reported as `clear`. The MMLU drop is
  below the three-point routing threshold and the NLL interval is entirely
  below zero. IFEval remains reported companion evidence. The compact report's
  `decision_bearing_for_behavior` is `false`, and the README, STATUS and batch
  log explicitly keep this Spark replay separate from the registered local-MPS
  singleton behavior comparison. The Spark MMLU and IFEval batch sizes of 8 and
  16 therefore do not replace the pending behavior protocol.

## Finding

**F1, release-blocking.**
`experiments/EXP-072-s3-adapter-access-gap/results/capability-spark-adapter.json`
is malformed. Its final bytes are `}` followed by a literal backslash, `n`, and
newline. `jq` and `json.load` reject the committed file with extra-data or
invalid-number errors. Removing those three trailing bytes in memory makes the
report parse and all numerical checks above pass, but the committed artifact
must itself be valid JSON for downstream readers and reproducibility. The
worker/coordinator should write a valid JSON file, update the result commit and
request a targeted result re-review against that successor hash. No score or
artifact should be recomputed.

The compact NLL provenance entries leave `argv_sha256` null and do not record
adapter-NLL launch or timing digests. The hashed NLL manifest contains the full
command and the output hash, so this is a non-blocking provenance completeness
limitation. The worker should fill those fields if the repair touches the
provenance writer.

**Disposition:** completed for the exact result scope with FIX-BEFORE-USE. The
next scientific gate remains the registered local-MPS singleton behavior run,
followed by its independent result review.

## Targeted successor re-review

**PASS for exact successor commit `df1c7d7e68a432c52fe63d167bde3f065cca2779`.**

The successor has parent `f9223863392d2c82407c5efe5b7efcadf56e5d79`. Its only
diff is the reported result-file suffix repair. The compact result now ends in
the normal closing brace and newline, and strict `json.load` parses it as an
object. The report still names code commit
`2f394d9610bffbdf59356c7aa5c5186d59efe977`, validator commit
`23396e51ffb751713f36bf89ae2560ba88d36cc2`, and branch `clear`.

The prior evidence checks were rerun against the repaired file. All six
manifest digests and every listed output digest still match. MMLU remains 57
subjects and 14,042 aligned records. IFEval remains 541 aligned records.
WildChat NLL remains 1,000 aligned items and 352,327 tokens. Recomputed deltas
remain MMLU −1.4527845 points for adapter minus base, IFEval strict +0.7393715,
IFEval loose +0.3696858, and NLL −0.7810849478 nats per token. The seed-0,
1,000-resample intervals remain identical to the report within floating-point
rounding. `decision_bearing_for_behavior` remains `false`, and the README,
STATUS and batch log still separate this Spark capability replay from the
registered local-MPS singleton behavior protocol.

The previously recorded nonblocking NLL provenance completeness caveat remains
unchanged. No inference, network access or artifact recomputation was used.

**Targeted disposition:** completed (successor result repair). The capability
result may proceed past this review. The next gate remains the registered
local-MPS singleton behavior run and its independent result review.
