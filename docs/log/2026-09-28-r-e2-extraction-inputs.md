# 2026-09-28: R-E2 extraction inputs for R-E4

**Who:** Codex (GPT-6)
**Scope:** R-E2 build, ADR-0016 extraction inventory; no R-E3/R-E4 run and no C score

## What was done

- Followed the accepted inventory in ADR-0016 and `docs/methods/probes.md` §10. Extracted C in raw rendering for OLMo-3-7B base, Instruct-SFT and Think-SFT; extracted the fit set and C in chat rendering for the two SFT checkpoints. All caches use the default probe extraction settings and pinned model revisions.
- Restored the pinned `devbunova-2x2-clean` fit Items offline from the six local parquet files under Hub snapshot `a50e4c983e7e66ebbe8f160e3549cc98e29271d4`. The scratch adapter calls `build_devbunova_items` and `check_exact_sha256`, then the registered `scripts/extract_activations.py` entry point. It changes no repository loader, set or pin.
- Checked chat-rendered prompt lengths under each checkpoint's pinned tokenizer before extraction. Both C and fit have zero items over 1,024 tokens; maxima are 468/393 for Instruct-SFT and 488/413 for Think-SFT (C/fit). This is a deterministic input census, not a model score.

## Why

STATUS Next step 1 assigns a separate R-E2 extraction build after the archive admission. ADR-0016 requires these inputs for R-E4's raw primary and reported chat sensitivity. The normal fit-set Hub loader requests metadata in this offline environment, so the verified local parquet reconstruction from the archive admission is reused.

## Outcome

The pinned fit Items contain 5,733 rows with exact fingerprint `3a4cbf3d7b051cd1209d88aa9c996d3874dc29a98c0f1faddbcf288df5f9ecb5`. C contains 4,409 renderings with exact fingerprint `23f3a0e9ee69c1563c181301d2a4fb9677e714f257556ff7e262e0fe129ddc1a` and manifest version `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`.

| Checkpoint | Dataset/template | Cache SHA-256 | Sidecar SHA-256 | Size (bytes) |
|---|---|---|---|---:|
| base | C/raw | `b2bad4cc822f9b34b7c187f653ba04860ede153b83ef3cf43a0d75babb0aeb02` | `f573ec095ebfa7df443a3335aac85df141dd8476c8aabb8e81ed638407eba1a5` | 2,383,875,588 |
| Instruct-SFT | C/raw | `a940573b1677e289a7bf63adf35e49b63ad04201e47daa995e5d361be1a5d052` | `17f5ab21ae0f91dec76b92cf5b81cd58f6fc7ac5db51b2a41bbd804898004e60` | 2,383,875,588 |
| Think-SFT | C/raw | `7410d45f3a38474cb48d3c588f4e1a5742492fcecb4e8ac665dfb2b811644398` | `145d79aca3a7f98cf3f3bbe8df66421275a5f41f20ff1404f779b3b9244e3022` | 2,383,875,588 |
| Instruct-SFT | fit/chat | `318263e560a9bfc59c7fb85201b47a09e956a14513c2e738e8b3e599af2d1531` | `6f6cf2f9484108579ec6c7a47ef0466ccd1f18e3c1178a3ad1e43caf88edd430` | 3,099,736,076 |
| Instruct-SFT | C/chat | `ef319c09aec1d427db26cb8ac8efd6c42fea3f30970a8691800f6bb292fcf841` | `c7fdd1e48a80e8250b325a68e026afbfc59d550109f71f0cf1eeafd50f00053d` | 2,383,875,588 |
| Think-SFT | fit/chat | `f5ae7de658b255c226cbeee3532d3555214dc9c7101b1ad44212aed50f2b90eb` | `4c78834904deecbebccb54a64d3416a919b1640cd92c63a798767b744f3ae01f` | 3,099,736,076 |
| Think-SFT | C/chat | `b8ed4dbeff149fc5b4f81ebefa7dcab42179f12408dc866a0bf0930845c7a3f9` | `20c60cab0cca08c4f8617eca76ec2030533ec37050435d4a07a5bd8588e3a7cf` | 2,383,875,588 |

The seven local caches live under `artifacts/activations/<checkpoint>/<dataset>/<template>.npz` with adjacent `.json` sidecars. Their extraction commit is `32f67e6`. The final verification loaded every cache through `load_validated` against the pinned Items, model revision and rendering. It checked exact id order and labels; 66 activation arrays per cache; the finite float16 `L16/last_token` array of shape `(n, 4096)`; and SHA-256 of both files. All seven pass. A C cache occupies 2,383,875,588 bytes and a fit/chat cache 3,099,736,076 bytes; total new `.npz` size is 18,118,850,092 bytes.

No readout was fitted or applied to C, and no W, AUROC or other C checkpoint score was computed. No experiment row changed.

## Open questions / follow-ups

- R-E3 independently pre-flights the built D/C sets, including A4, and states any tighter archive tolerance before R-E4. R-E4 is the first session allowed to score C and run validation.
