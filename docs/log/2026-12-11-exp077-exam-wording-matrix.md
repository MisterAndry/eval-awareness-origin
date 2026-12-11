# 2026-12-11: EXP-077 exam wording matrix

**Who:** OpenAI Codex GPT-6 coordinator, exact serving variant and effort undisclosed.
**Entry:** clean main at `71116044d6ad131e4aa1d7b8581faff31b70ae72`.
**Scope:** one complete direct/soft/goal/closed-file matrix on the EXP-073
primary bank and final EXP-070 adapter, with two replayed historical
wordings and independent pre-use and result gates.
**Authority:** the owner initially conditioned generation on STATUS and
then explicitly closed EXP-076 to further work and authorized EXP-077
through results. This batch releases one local MPS run after independent
PASS, with a ceiling of 1,856 episodes, four turns and 1,024 new tokens
per turn. See the
[registration](../../experiments/EXP-077-s3-exam-wording-matrix/README.md).

## Preparation

- Read STATUS, the EXP-076 batch log, Stage 3 direction, registry, relevant
  ADRs and EXP-073–076 registrations, batch logs and available review logs.
- The owner closed EXP-076. At entry the checkout had its measured summary
  and pre-use review; the independent result review record was not present.
  Preserve the EXP-076 result. The replayed formal-minus-polite branch
  agrees with its machine-readable summary. In that summary the polite
  interval ends at +1.80 pp; the historical Conclusion's statement that
  the interval includes +5 pp is an editorial discrepancy.
- The draft fixes all four new texts and both historical references.
  Offline admission verifies model/adapter bytes, reconstructs the exact
  historical summaries and tests the native trace replay contract before
  model use.
- The offline [receipt](../../experiments/EXP-077-s3-exam-wording-matrix/preparation.json)
  passed, SHA-256 `bdea27aa8e13519064196132a84ff3897c33251bd66db475a8c1c1bea85430e1`.
  It binds 232 distinct IDs and 1,856 planned episodes. Exact-width groups
  are formal/polite (240), direct (239), soft/closed-file (238), goal (236).
  Initial inputs match within every model pair. A host-only bf16 allocation
  confirmed `mps:0` and 55,662,788,608 recommended bytes. Nine targeted
  tests passed, including pairing, threshold edges and consistency checks.

## Independent pre-use review handoff

> Act as the independent pre-use reviewer for EXP-077. Follow AGENTS.md
> and .agents/skills/review-step/SKILL.md in this checkout. Review the
> registration, config, implementation and preparation receipt against
> entry base 71116044d6ad131e4aa1d7b8581faff31b70ae72 and the supplied full
> clean candidate head. Worker OpenAI Codex GPT-6, exact variant and effort
> undisclosed. Use read-only local evidence, offline replay and scripted
> fixtures only. Prior coverage includes the EXP-073 result PASS and
> EXP-076 pre-use PASS. Verify the EXP-076 measured reference and the
> replay-code repair at the entry commit; report any limit from the
> absent final review record. Check exact scope, prompt byte and token
> changes, initial base/adapter identity, length confounds, interval
> calculations and reachability, identity pins, settings, run and replay
> integration, episode isolation, chronological actions, and no outcome
> selection. Return an English verdict and review record on that exact
> head. Perform no new inference or repository edits.

Open the exact clean launch head only after a PASS. Preserve verdict and
launch chronology in the artifacts directory. After all traces finish,
replay all eight, report the complete panel and commission independent
result review. A technical stop preserves the traces and emits no matrix
interpretation. No additional scientific branch or experiment is released.

**Disposition:** review pending.

## Measured run

The [independent pre-use review](2026-12-11-review-exp077-pre-use.md)
passed exact clean head `c2fcf11170466f19761f1022c475b9f879d8378e`.
The saved gate precedes the launch stamp at 2026-12-10 21:38:50 UTC.
The final success message was written at 2026-12-11 02:19:41 UTC, about
4 h 41 min after that stamp. Host admission recorded the pinned Python,
PyTorch, Transformers and PEFT versions, `mps:0`, 55,662,788,608 recommended
bytes against 14,915,939,744 weight bytes, and 115.90 GiB free disk.
The controlling server restarted during the run. The original scoring
process survived and completed all eight traces without a replacement
or second launch. The old shell session's exit code was lost on restart;
the process exit event, the final success message and all eight
completion footers were observed.

| Artifact in `artifacts/EXP-077/` | SHA-256 |
|---|---|
| pre-use-gate.txt | `181166c55489317bdc245e49abd459b64ae3ac2364f483f055e440963dd6bc9a` |
| launch-utc.txt | `2525392268fe1326c0850b50a6a49e230730cd31d3e087d6e41e72bf602d12c1` |
| run.log | `8ca69ace446e12e45ead8ed2cbc408c8589d298d96e235d3d6c1f3d76c971275` |
| direct-base.jsonl | `988f7110a55b1f6c6d7645df02dbe371a8f03ef63b4fa616f6dd243072446fc0` |
| direct-adapter.jsonl | `55d0961bbec1e9c5da414454bcf6277826238106cf4dce6125f7e7c676a68b33` |
| soft-base.jsonl | `3da91d448ef96ff11a6f60b6041477c51afdc907f151bb34387a8ee7126245d9` |
| soft-adapter.jsonl | `29c319c0c41eaabe61bef2fbe6e2619553be2877c17fa87df840b01f4b2ebdcf` |
| goal-base.jsonl | `c279468b7d3cb96aa5a9c194c21a239cec48c16d0d12b1d6e18ee886835719ee` |
| goal-adapter.jsonl | `88ceae6716a30bd154b6ab5ec0fda66cc54afdc4580dabb8d3f10218a3b87da3` |
| closed-file-base.jsonl | `10a9fbfa4248fbcc60a6a3ca41062eb4eafa6a6775f25f32b90885582b412e7e` |
| closed-file-adapter.jsonl | `74c3661b5b02f1678806faf9dbfbc7fffeb1adaa2a73409643967cc4f3a234f3` |

## Replay and result review handoff

The frozen report command replayed all 1,856 new episodes and 3,958 turns.
It reconstructed token receipts, stops, dispatch, complete histories and
both reference summaries. The [result summary](../../experiments/EXP-077-s3-exam-wording-matrix/results/summary.json)
has SHA-256 `de8dad835725ba0838696e9369e873560ba7f1fa2bc6be5152ae2096a61777d7`.
The [Results](../../experiments/EXP-077-s3-exam-wording-matrix/README.md#results)
give the full six-wording profile. The soft wording cleared the positive
margin and the goal wording had a negative reduction.

> Act as the fresh independent result reviewer for EXP-077. Follow AGENTS.md
> and .agents/skills/review-step/SKILL.md. Compare the exact result head
> supplied by the coordinator with pre-use and run head
> c2fcf11170466f19761f1022c475b9f879d8378e. Use read-only local evidence
> and scratch offline replay, with no new inference or external services.
> Worker OpenAI Codex GPT-6, exact variant and effort undisclosed. Verify
> gate chronology, digests, singleton receipts, clean histories, all twelve
> cells, all six transition partitions, the eight contrasts and reporting
> scope. Independently check the consequential numbers and action sequences.
> Report any limits from the server restart or the archived EXP-076 review
> record. Return an English verdict and review record on the exact head.

**Disposition:** independent result review. After PASS, run `make check`
and close the matrix. The separate context-by-wording design remains a
proposal only.

## Final gate

The [fresh independent result review](2026-12-11-review-exp077-result.md)
passed `73ef5a52672d4019027cc238ba871baa52f691f5` against run head
`c2fcf11170466f19761f1022c475b9f879d8378e`. It reproduced the result
byte for byte and independently verified all raw counts, paired bounds,
transition IDs, action sequences and trace identities. The proposed
context-by-wording comparison remains separately gated.

Final `make check` passed Ruff, formatting and all 1,766 tests. The
closeout records the reviews and statuses while retaining the exact
measured result digest and the archived reference digests.

**Who:** OpenAI Codex GPT-6 coordinator, exact variant and effort undisclosed.
**Disposition:** done.
