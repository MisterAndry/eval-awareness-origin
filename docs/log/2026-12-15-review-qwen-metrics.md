# 2026-12-15 Qwen metric reference reviews

Two independent read-only assignments under [review-step](../../.agents/skills/review-step/SKILL.md).
Both received the [batch scope](2026-12-15-qwen-metrics.md#reference-handoff)
without worker conversation. OpenAI GPT-6.3 Astra xhigh requested for
each. Identities below as reported. Their historical checks concern
the tracked reports only.

## Scientific evidence

**PASS** — Scientific accuracy of the Qwen metric reference, `9c28598fd310c6bde839aa9688fbf8aa32ee6c0f` through `cfa2c691db01cc3df560662beb5878e14f9710e2`. Clean `research/qwen-metrics` at entry and handoff. No required revisions.

Fresh read-only reviewer without worker context. Worker and reviewer both OpenAI Codex GPT-6, same provider and model family, precise variants and effort unverified. Prior outcome reviews stand. Full review not due (editorial index of reviewed measurements).

Checked all 79 rows and narrative against the 14 source reports, paired analysis and 14 audits. All version, ledger, mode, platform and seed fields agree with the manifest and study records. Independently reproduced both handoff SHA-256 values. `git diff --check` passed. Checked signed-return eligibility, shared calls, task-level intervals, conflicting submissions, completion bounds and alternative readings. In particular, EXP-102’s interaction loses its strict sign without the hyperbolic task, and EXP-105’s complete pattern remains unresolved under the broader reading. Both qualifications are preserved.

An optional clarification for `q110-grade` and Retention is that the Spark C reader sets **partially overlap**. Three tasks opened in both modes according to [the paired table](../../experiments/EXP-096-s3-qwen-reference-spark-thinking/paired.md#what-the-two-modes-did).

Tracked reports and metadata only. No private evidence, replay, rescoring or new analysis. Coordinator to complete the separate usability review and offline checks before local integration.

## Engineering and usability

**PASS — engineering and future reader usability, 2026-12-15.** No required changes. Fresh read-only review of `research/qwen-metrics` from `9c28598fd310c6bde839aa9688fbf8aa32ee6c0f` through `cfa2c691db01cc3df560662beb5878e14f9710e2`. Clean at entry and exit. Worker and reviewer both OpenAI Codex, GPT-6 family, OpenAI provider. Exact variants and efforts unverified. No inherited worker discussion or personal memory.

- Followed the roadmap, registry and findings links to the reference. Verified 79 unique row anchors across eight sections, all 181 fragment links against tracked headings or anchors, and both SHA-256 values in the batch log. The documented `self_check` filter found seven rows. The selected offline pytest and whitespace check passed after confirming checkout-local imports.
- Followed the paired access analysis, prior consequences, `q115-switch` versus `q115-override`, review targets and label swaps to their reports. The index distinguishes access from subsequent submissions, alternative interpretations from unfinished paths, replies from paths and paired changes from within-path replacement. It preserves conditional reader selection, uncertainty, overlap and the prohibition on pooling. The linked Spark comparison establishes that the different reader sets overlap.
- In external scratch, adding an existing reviewed null-return observation produced the expected Markdown line. Inserting it triggered the checksum guard. Updating the digest then passed. The test rejected a duplicate ID, a wrong seed, inverted bounds, a broken citation, a page-only value change, a synchronized plausible value change and a changed source. Heading and guidance edits alone pass, so reviewers must still inspect navigation and prose. A few filtered entries such as `q119-series` refer to preceding rows for context. Their direct citations remain usable.
- Tracked reports only. Historical reviews stand. No private evidence, rescoring, model execution or external access. Full transcription is separately assigned. Full research review **not due (navigation and transcription within unchanged evidence and decisions)**.

**Disposition — continue.** Coordinator to file this record, reconcile the transcription review and run full offline checks before local integration.

## Wording recheck

**PASS — targeted usability recheck, 2026-12-15.** `cfa2c691db01cc3df560662beb5878e14f9710e2` through `5d132873dbdee2b8be7c05657d32d84c074ad3cf`. The four revised fields agree with the tracked reports. The new Spark C link confirms partial reader overlap. Values, units and bounds remain unchanged. Independently reproduced the page, TSV and combined checksums. Offline metric test and whitespace checks passed. Same reviewer and read-only limits, clean checkout. No further fix required.
