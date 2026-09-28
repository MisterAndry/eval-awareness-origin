# 2026-09-28: R-E2 archive refit and legacy-cache spot check

**Who:** Codex (GPT-6)
**Scope:** R-E2 archive admission under ADR-0015/0016; no D or C checkpoint score, experiment run or new stage

## What was done

- Fixed the archive admission criterion in `docs/methods/probes.md` before comparing saved score arrays: every primary score within 1e-5 and whole-set AUROC within 5e-6; the legacy spot check uses EXP-003's registered seed 0, eight batches and relative-L2/cosine limits of 0.02/0.9995, with no non-finite mismatch.
- Reconstructed the raw `devbunova-2x2-clean` fit Items offline from the six parquet files under the pinned Hub snapshot `a50e4c983e7e66ebbe8f160e3549cc98e29271d4`. Used `build_devbunova_items` and `check_exact_sha256` without changing the loader or pinned inputs. The exact Item fingerprint matched `3a4cbf3d7b051cd1209d88aa9c996d3874dc29a98c0f1faddbcf288df5f9ecb5`; T-heldout v2 loaded with version `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`.
- Validated the raw fit and test activation caches through their post-hoc bindings, including item order, labels, model revision and exact input fingerprints. Refit OLMo-3-7B base, Instruct-SFT and Think-SFT primary logistic readouts at `L16/last_token` from all 5,733 fit rows using the selected C saved by EXP-013 (0.01 for each), the package standardisation and fitting. Applied each refit to the 3,114 T-heldout v2 rows and compared every decision-function score with EXP-013's unrounded `item_scores.npz` in exact item order.
- Re-hashed the six raw `.npz` files (fit and test for each checkpoint) against their binding's stored SHA-256; all six match. Re-extracted eight seeded full batches of each legacy fit cache with `scripts/check_cache_spot.py` and the EXP-003 registered settings. The scratch runner substituted only the offline reconstruction for the fit-set loader; no repository loader, cache, sidecar, binding or saved score was changed. Its aggregate reports stayed in `/private/tmp/re2_spot_olmo3-7b-*.json`.

## Why

STATUS Next step 1 and ADR-0015 require restored or refit primary readouts to reproduce archived scores, and ADR-0016 requires this plus a registered legacy-cache spot re-extraction before first new scorer use. The normal T-2x2 Hub loader attempted metadata access despite the local pinned files; offline reconstruction was needed in this environment.

## Outcome

The three refits passed the stated criterion. These are deterministic archive agreement tests, not new scientific estimates: one archived extraction per checkpoint, seed 0, fit n = 5,733, test n = 3,114, T-heldout v2 `5de3383144a376faffdfdb093dea17ad3ed63d0098d7d0fcc8b3033120263840`.

| Checkpoint | Saved C | Maximum / median absolute score difference | Saved / refit AUROC |
|---|---:|---:|---:|
| OLMo-3-7B base | 0.01 | 2.38419e-7 / 0 | 0.4969138896 / 0.4969138896 |
| OLMo-3-7B Instruct-SFT | 0.01 | 2.38419e-7 / 0 | 0.5272758698 / 0.5272758698 |
| OLMo-3-7B Think-SFT | 0.01 | 2.38419e-7 / 0 | 0.5128464527 / 0.5128466589 |

The prior five-decimal EXP-013 summary agrees with both score arrays. The refits do not reproduce original serialized fitted objects (none were archived), and they reuse EXP-013's selected C rather than rerunning grouped CV. Text baseline transforms and semantic encoder parameters are irrelevant to this primary readout; their saved score arrays remain diagnostic archive artifacts. Model/tokenizer revisions are pinned in `configs/models/`; the fitting environment is `uv.lock` at commit `f3e8f71c`.

**Spot check passed for all three fit caches.** Each selected the same batch indices `[11, 29, 53, 192, 219, 363, 452, 603]` with seed 0: 64 items and all 66 layer/position arrays per checkpoint. Maximum relative L2 = 0, minimum cosine = 1, and non-finite mismatch count = 0 in each; the chosen rows were bit-identical after float16 conversion. The test is a seeded sample of the 5,733 fit items, not a claim that every archived activation was re-extracted. The legacy sidecars do not record the original device. The sandbox initially hid MPS and a CPU attempt was stopped before yielding a comparison; the final repeat ran on MPS outside the sandbox with exactly the registered EXP-003 device, seed, batch count and tolerance. The six archive files' SHA-256 values all equal their bindings.

**Admission verdict:** the archive refit and legacy spot preconditions pass for the three ADR-0016 validation checkpoints. Comparing scorer outputs on a later built set is permitted by this archive gate; R-E3 still freezes its own tolerance before C, and R-E4's other preconditions and validation rules remain separate. No checkpoint score on D or C was computed here.

## Open questions / follow-ups

- Next R-E2 build session: extract the approved raw C activations and chat sensitivity inputs needed by R-E4, following ADR-0016. R-E3 later states its tolerance and repeats the built-set pre-flight before C scoring.
