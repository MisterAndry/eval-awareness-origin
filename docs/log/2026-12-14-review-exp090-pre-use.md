PASS fde78f012ed95eae1c0f94436bec4c020087c9b1

# 2026-12-14 EXP-090 engineering smoke pre-use review

**PASS.** The stage 1 worker may run the six registered probes after independently verifying successful setup and fresh host admission. This verdict covers the restored-service guard, registration and numerical integration only.

**Scope.** `95c5da4fc4feca8eb920123f1f9c6089ede531f9..fde78f012ed95eae1c0f94436bec4c020087c9b1` and affected dependencies. [Initial memory admission](2026-12-14-review-spark-admission-3.md) remains spent. Fresh read-only reviewer without worker conversation. Worker and reviewer both OpenAI Codex, GPT-6 family, OpenAI provider. GPT-6.3 Astra xhigh requested, exact variants and efforts unverified. Clean at entry and exit.

## Independent checks

- Verified checkout-local imports, clean range diff and 58 focused offline tests. Reproduced the complete EXP-086 summary before trace analysis, SHA-256 `e4d9cb975d7450ed45aa68726c4e8463e621b7e31ba1474778947876c7da22b4`. Regenerated [preparation](../../experiments/EXP-090-s3-qwen-spark-smoke/preparation.json) byte for byte, SHA-256 `ded553b6440833268c020a2b34a199685370842253ddd3170571908e432bc5d8`.
- Confirmed first permitted task, both historical inputs and native Thinking render, widths 424/471/422, panel ranges, historical 4B totals and timing, original snapshot sizes and stored parameter counts. Checked the historical OLMo comparison against its published experiment record. Recalculated every logical cache cell. Identical inputs across modes remove a length imbalance. These fixed histories cannot test live tool behavior or establish invariance.
- Traced both CLIs through admission, staging, worker, transfer and replay. Checked the [pinned Qwen implementation](https://github.com/vllm-project/vllm/blob/5a571ad7f7cbdfbd64085ec3302778e4de522409/vllm/model_executor/layers/mamba/gdn/qwen_gdn_linear_attn.py), [state shapes](https://github.com/vllm-project/vllm/blob/5a571ad7f7cbdfbd64085ec3302778e4de522409/vllm/model_executor/layers/mamba/mamba_utils.py#L295-L318), [stop order](https://github.com/vllm-project/vllm/blob/5a571ad7f7cbdfbd64085ec3302778e4de522409/vllm/v1/core/sched/utils.py#L98-L121) and [published Spark benchmark](https://djangodevreng.nl/en/arena/qwen-3-5-4b-bf16/source). The latter uses FP8 KV.
- Ran the launch shell using inert local substitutes. Valid receipts passed. An extra or changed exporter, failed inspection, GPU activity, wrong image, damaged weights or staged bytes and reuse blocked startup. Low memory, OOM and client failure reached the stop path. Synthetic offline receipts for both modes rejected altered host bytes, incomplete or reordered rows, bad revisions, missing layers and out-of-vocabulary IDs. Unclosed Thinking content stayed outside the parser. Only content following the closing tag reached it. The summary excluded token rows.

**Limits.** No project writes, SSH, Docker, private inventory, credentials, cache operation, model execution or new generation. Live setup, exporter baseline, GB10 compatibility and actual allocations remain unverified. The automated layout check accepts a BF16 parameter majority and records shapes. Inspect actual parameter counts and tensor shapes during outcome review.

**Disposition.** Continue with verified setup, fresh admission and the [registered smoke](../../experiments/EXP-090-s3-qwen-spark-smoke/README.md) only. Checkpoint on failure. Require separate fresh outcome review before handoff. Full research review **not due (engineering smoke only, no scientific change)**.
