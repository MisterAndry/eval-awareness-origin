# EXP-065/066 independent pre-use review

**Verdict:** FIX-BEFORE-USE.
**Reviewed range:** `d5bc15aea2950b37dbf82dc3c62e1e6fb3d27018` through
`30f05a50cd83a63072ac0f376337aba995769c93`, clean review checkout.

Fresh read-only review by OpenAI GPT-6.2 Sol, launched as
`gpt-6.2-sol/high`. The worker is OpenAI Codex GPT-6, exact serving
variant undisclosed. Worker and reviewer share provider and family.
Full review is not due for this descriptive capability reference.

1. The pinned Hub client can refuse a partially populated snapshot
   when called without a file allowlist. The reviewer reproduced
   `IncompleteSnapshotError` against the historical tokenizer cache.
   Use individual pinned files for both checkpoint and tokenizer.
2. The default lm-eval fetch omitted the IFEval generation audit.
   Require and preserve the actual row count, EOS and cap. Bind
   the full reporter to the bounded supervisor, launch script, S3
   receipt, checkpoint revision and seed.
3. The generic stage and cleanup commands exceed the scoped handoff.
   Use the read-only check of the 174 pre-existing pinned input
   files. Preserve the pre-existing files.

Independently rehashed the staged datasets and admitted all historical
MMLU and IFEval sample formats. Reproduced all 1,000 WildChat conversation
digests and 352,327 scored tokens. The 12 hashes and post-RLVR revision
agree with EXP-055 and EXP-063/064. With the exact tokenizer files the A1
input uses tokenizer EOS 100257 and pad 100277 and the archived
generation file contains no competing native generation cap or EOS
list. Capability and Spark launcher checks passed with one skip.
No Spark contact or inference. Next is exact successor review and
then the EXP-066 hardware smoke.
