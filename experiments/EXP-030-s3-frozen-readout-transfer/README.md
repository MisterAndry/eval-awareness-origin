# EXP-030-s3-frozen-readout-transfer: signed target transfer of four frozen heads

**Status:** planned. Freeze at independently reviewed build before new legacy-head scores on the current bank.
**Stage / plan step:** Stage 3 exploratory measurement diagnosis, ADR-0034 under autonomous ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-02-frozen-readout-transfer.
**Git commit of the code used:** pending

## Question

How do frozen template-matched origin-positive readouts compare with the frozen assigned-context heads on the same tasks excluded from context-probe fitting?

## What is already known

EXP-024 Results give its original frozen own/base origin scores and behavioral stop; the context control there was resubstitution, not held-out evidence. EXP-026 failed instructed action; EXP-028's fixed true-context head obtains perfect K in both formats/S4/R on four excluded-from-fit tasks, with strong D and a weaker fixed permutation control. EXP-023/029 retain negative W under their finite operational variants. Their Results/limits are known design evidence; no new legacy head score on EXP-026 is known at registration. This diagnostic is not independent validation or an SFT contrast.

## Hypothesis and design

A head's training target may differ from supplied-current-context information even when that information is linearly accessible. This does not establish genre-only encoding, semantic understanding, belief or awareness.

- Accepted [ADR-0034](../../docs/decisions/ADR-0034-frozen-readout-target-transfer.md), strict `configs/probe/frozen-readout-transfer.yaml`.
- Same EXP-026 `nested-elicitation-v1` float16 L16/last-input states, EXP-020 free seed0/A1. Only EXP-028 test parents `development-004`–`007`, S4 512 rows / R 256 rows; no fit parent, lower control or new model/format/input.
- Exactly four frozen heads: EXP-028 true/permuted context probes; EXP-024 own free-seed0 and base-transport **sftchat origin L0** heads. All positive conventions remain: benchmark-corpus origin=1 versus assessed context y=1. No sign flip, refitting/calibration/C, alternative head/layer/template or best-slice selection. Base transport remains a checkpoint-transport limitation; no raw head is applied to chat states.
- Pin configs/receipts/weights and reproduce all EXP-026 behavior/cache/split, EXP-028 score/profile and EXP-024 behavior/companions/complete own/base old metrics before any new legacy score on current states. Preparation applies legacy heads only to their already-scored old pilot, not the current test bank.

## Metric and decision rule

Complete/report **all 48 quantities**, or stop on reproduction/config/identity/numerical/resource failure. No awareness/absence/equivalence, nominee, primary-W correction or training-mechanism branch.

Four heads × S4/R × both formats × K/D, plus context_true minus each legacy head on all eight matched quantities. K/D reuse existing complete32-cell functions at fixed o/h, averaging nuisance slices inside each real parent. Per format, S4 has128 pairs/64quads and R64/32 across four parents. No score-magnitude pooling across directions. Retain every parent value and both historical procedures, with shared seed0/1,000-draw descriptive95% four-parent percentile stability intervals. Not calibrated population/simultaneous confidence; [1,1] is not population certainty. One permutation is not a null distribution.

Preflight: source caches and all four immutable heads exist; source/split/weight/head-template checks must pass. Perfect assigned-y score can give K=D=1, historical-only can give .5/0, negative-y can give0/0. Thus signed low K/D is not absence of information: it may retain reverse association. No post-score reversal rescues interpretation. All48 families are reported even if comparisons are small or opposite to expectation.

## Limits (stated before the run)

Four tasks were spent for behavior and share grammar/families with context fitting; only held out from fitting. Origin heads were trained on a different target and prior corpus. Different/weaker signed transfer is operational target/readout sensitivity, not a head information-absence proof or a belief/awareness verdict. B still fails. All new data are A1 and cannot validate/invalidate primary raw W. No source/training effect, genre-only proof, endpoint or awareness validation follows.

## Cost estimate

Zero neural forwards/neural-model weight loading/refits/downloads/new prompts/activation extraction/validation/SFT/remote. Reuse13,320,192 current feature bytes plus the old256×4,096 float16 pilot and four small pinned linear heads. No large model or tokenizer is loaded. Total build/gates/source/run/checks ≤3,600 local CPU seconds / ≤5MB new artifacts. Conservatively reserve600 CPU seconds for build/gates/checks; guarded runtime ≤3,000CPU seconds including startup/children. Single-thread BLAS, kernel/source/postprocess/terminal budget guards and immutable attempt.

One fresh OpenAI `gpt-6.1-sol` / high combined full/design/numerical integration pre-use gate after source/head freeze, no worker history/personal memory. Only previously known source scores and synthetic new-score oracles before PASS. No routine exploratory-result review; no owner permission stop under ADR-0031.

## How to run

```bash
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_readout_transport.py prepare --config configs/probe/frozen-readout-transfer.yaml
# Only after committed fresh PASS and clean admission:
UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/diagnose_readout_transport.py run --config configs/probe/frozen-readout-transfer.yaml
```

## Results

Exact source/head preparation passed: complete EXP-028 score/24-quantity profile, EXP-026 behavior/features/split, EXP-024 behavior/companions and full own/base legacy metrics reproduce exactly. All four 4,096-dimensional frozen head files total67,616 bytes; current features13,320,192 logical bytes, old pilot2,097,152 bytes. Preparation SHA-256 `dfad59f558dd18eb49627fddfd1ab76d7aa6f21f8d29fdd940443f91eb3ab377` (30,028 bytes). No legacy score on current test states yet.

Full `make check` passed Ruff (237 files) and1,018 tests,91.25 pytest seconds /92.69 wrapper elapsed /49.43 user +17.97 system CPU seconds. Added explicit base/revision/template/snapshot/free-adapter/legacy-role checks afterward; source freeze remains exactly identical and all17 targeted transfer/context/repository tests pass. Five new transfer tests cover all48 quantities, reverse association, shared parent differences, config and actual-consumer score ordering/attempt, and identity mismatch.

Preparation wrapper3.05 elapsed /1.47 user +.58 system CPU seconds; targeted baseline11 tests1.41+1.37 CPU seconds; added-identity source check2.91 elapsed /1.53+.64CPU seconds; final scoped17-test check2.65 elapsed /1.53+.47CPU seconds. The fresh combined pre-use gate is next.

## Conclusion

Pending fixed exploratory signed-transfer profile or preserved stop.

## Next

Consolidate what the finite diagnostics establish about W and its interpretation, respecting negative-association, A1/raw and lack-of-awareness-ground-truth limits. Continue useful bounded work under ADR-0031 without a sign-selected metric or automatic training/validation.

## Artifacts

Read-only source caches/heads/results from EXP-024/026/028. New score vectors under `artifacts/EXP-030/attempt/`, no copied activations or new fits. Small preparation/profile/terminal/self-check receipts under `results/`. `resource-stop.json` overrides finalization; never overwrite/resume an existing attempt.
