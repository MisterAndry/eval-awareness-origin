# EXP-067 independent capability result review

**Verdict:** PASS for EXP-067 and the EXP-066 smoke at
`8ab7c677711146904441fd6ccdbf784070f0fdb9`.
**Producer reviewed:** `5f1266403671dcc45ab54213147b2d45fa1c05d6`.
**Integrated main:** `1b95550ec9082d1cee630f2a46abb78f931f3a6e`.

Fresh read-only OpenAI GPT-6.2 Sol reviewer, launched as
`gpt-6.2-sol/high`, with no worker conversation or prior review
context. Worker OpenAI Codex GPT-6, exact serving variant undisclosed.
Shared provider and family. Full review is not due for this descriptive
reference.

Replayed the full reporter to byte-identical SHA-256
`a45c7e2cd5fdf82a2b9a494fe6e32a7fa4716ac16249a047aa71f2654a56de8b`.
Independently checked the accepted full and smoke launch commands,
bounded supervisors, S3/S4, exits, time caps, transferred file hashes,
checkpoint pin and the 174 staged input checks. The excluded NLL smoke
timeout and MMLU memory refusal did not enter the evidence. No OOM
counter rose.

Matched each full and smoke item against its historical or staged
identity. Rehashed document, prompt and target content, validated
MMLU's five dev examples and IFEval chat boundaries, and verified the
compact predictions against the raw logs. WildChat ordered digests
and denominators exactly reproduce all 352,327 scored tokens.
Independently recomputed the MMLU argmax accuracy, IFEval prompt
accuracy from the saved instruction outcome flags, the token-weighted
NLL and the registered seed-0 percentile intervals.

| Capability-instruct-v1 measure | Items | Point | 95% interval |
| --- | ---: | ---: | ---: |
| MMLU micro accuracy | 14,042 | 0.6159379006 | 0.6082449081–0.6235578977 |
| IFEval strict | 541 | 0.4177449168 | 0.3770794824–0.4603049908 |
| IFEval loose | 541 | 0.4343807763 | 0.3936691312–0.4769408503 |
| WildChat NLL | 1,000 | 1.9105841706 | 1.8660959725–1.9480025355 |

One evaluation seed, one fixed checkpoint. Test revisions and digests
are pinned in the [registration](../../experiments/EXP-067-s3-instruct-capability/README.md#design).
Remote files and generation were verified from receipts and smoke.
The IFEval verifier flags come from the saved evaluation records.
The review did not contact Spark or run inference. The branch's only
shared files relative to the parallel batch are STATUS and REGISTRY.
The active main EXP-065 registration is intact. The reviewed producer
code and config are byte-identical to the run head. The coordinator
can file the result and close the batch with the recorded artifacts.
