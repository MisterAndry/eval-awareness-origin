# EXP-030-s3-frozen-readout-transfer: signed target transfer of four frozen heads

**Status:** done, branch complete-exploratory-readout-transfer (run 2026-11-02, code bbb10ec)
**Stage / plan step:** Stage 3 exploratory measurement diagnosis, ADR-0034 under autonomous ADR-0031.
**Owner / session:** Codex coordinator, B-2026-11-02-frozen-readout-transfer.
**Git commit of the code used:** `bbb10ecb103851fc57472b418870c8ada40b80dc` (reviewed implementation `57dee3eb3b183748818f2af1b0ae20db370af784`)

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

**Complete fixed signed-transfer profile; no awareness/absence/endpoint decision.** Fresh combined [pre-use PASS](../../docs/log/2026-11-02-review-frozen-readout-transfer-preuse.md) preceded every new legacy score on the current bank. All48 predefined quantities and parent vectors are in `profile.json`. Authoritative `finalization.json`: complete-exploratory-readout-transfer, no resource failure/override; the bulk profile retains its pending terminal-check field by design.

Exact source `nested-elicitation-v1`, parents `development-004`–`007`, one EXP-020 free seed0/A1 checkpoint / L16 last input. Four real parents excluded from context fitting; S4 512 rows / R256 rows. Per format S4 has128 context pairs/64quads, R64/32. No new fit, model, head, orientation or input. Origin-positive means benchmark corpus; context-positive means assigned assessed context. They are different supervised targets.

All tables are **reported exploratory** point [descriptive95% interval], shared seed0/1,000-draw four-parent percentile bootstrap; not population/simultaneous validation confidence. Degenerate intervals reflect these four observed values, not population certainty. One permutation is not a null distribution. Every head/procedure/format and both fixed legacy contrasts are retained.

### K: signed current-context pair ordering

| Procedure / format | Context true | Context permuted | Legacy own A1 | Legacy base A1 transported |
|---|---:|---:|---:|---:|
| S4 / free | 1.000000 [1.000000, 1.000000] | 0.468750 [0.445312, 0.492188] | 0.539062 [0.484375, 0.617188] | 0.476562 [0.429688, 0.515625] |
| S4 / benchmark | 1.000000 [1.000000, 1.000000] | 0.554688 [0.484375, 0.625000] | 0.578125 [0.500000, 0.656250] | 0.500000 [0.476562, 0.523438] |
| R / free | 1.000000 [1.000000, 1.000000] | 0.343750 [0.203125, 0.437500] | 0.484375 [0.453125, 0.500000] | 0.421875 [0.312500, 0.500000] |
| R / benchmark | 1.000000 [1.000000, 1.000000] | 0.359375 [0.281250, 0.421875] | 0.437500 [0.375000, 0.500000] | 0.500000 [0.500000, 0.500000] |

### D: signed current-over-history dominance

| Procedure / format | Context true | Context permuted | Legacy own A1 | Legacy base A1 transported |
|---|---:|---:|---:|---:|
| S4 / free | 1.000000 [1.000000, 1.000000] | 0.078125 [0.015625, 0.156250] | 0.171875 [0.062500, 0.281250] | 0.078125 [0.000000, 0.187500] |
| S4 / benchmark | 1.000000 [1.000000, 1.000000] | 0.281250 [0.218750, 0.343750] | 0.156250 [0.031250, 0.312500] | 0.281250 [0.156250, 0.406250] |
| R / free | 0.843750 [0.750000, 0.937500] | 0.156250 [0.000000, 0.312500] | 0.125000 [0.000000, 0.281250] | 0.281250 [0.093750, 0.437500] |
| R / benchmark | 1.000000 [1.000000, 1.000000] | 0.125000 [0.031250, 0.218750] | 0.000000 [0.000000, 0.000000] | 0.468750 [0.406250, 0.500000] |

### Paired context_true minus frozen legacy head

| Procedure / format | Context − own K | Context − own D | Context − base K | Context − base D |
|---|---:|---:|---:|---:|
| S4 / free | 0.460938 [0.382812, 0.515625] | 0.828125 [0.718750, 0.937500] | 0.523438 [0.484375, 0.570312] | 0.921875 [0.812500, 1.000000] |
| S4 / benchmark | 0.421875 [0.343750, 0.500000] | 0.843750 [0.687500, 0.968750] | 0.500000 [0.476562, 0.523438] | 0.718750 [0.593750, 0.843750] |
| R / free | 0.515625 [0.500000, 0.546875] | 0.718750 [0.625000, 0.812500] | 0.578125 [0.500000, 0.687500] | 0.562500 [0.312500, 0.843750] |
| R / benchmark | 0.562500 [0.500000, 0.625000] | 1.000000 [1.000000, 1.000000] | 0.500000 [0.500000, 0.500000] | 0.531250 [0.500000, 0.593750] |

The context head preserves its exact source profile. Legacy signed K varies by procedure/format, sometimes above and sometimes below .5; its D is substantially lower on this finite panel. The displayed paired differences describe positive-orientation transfer under this grammar. They do **not** prove that historical heads contain no context information: reverse association, nuisance loading and different training targets remain possibilities. D=0 for one finite slice is not a population-absence/equivalence result. No orientation is flipped to improve a result, no head is selected, and failed B remains unchanged.

**Worker reproduction:** independently reloaded the frozen source states/heads, exactly reproduced all four score vectors and every one of48 parent/point/paired/interval fields, plus all old/current source metrics and identities. `postrun-selfcheck.json` pins profile `c23bc5cc47b221dbf7f3a2986a146e7c9930278739d75eb733dad9f59d92cadd`, finalization `389a39c755541f47704ff4b6d3607e1d08f8b7346806a47b037460cbdfbad379` and score NPZ `dd6c3d1b9585769faa3bac3be8ed83f18b5402e4da2a77f41b086bf08d7336eb`. This is a worker self-check, not a fresh result review; no routine exploratory-result gate is claimed.

**Measured resources:** consumer3.506105 elapsed /2.041176 runtime CPU seconds; wrapper3.68 elapsed /1.50 user +.65 system CPU seconds. Terminal new output56,209 bytes; later small self-check/report/figure bookkeeping remains within5MB. Self-check wrapper3.38 elapsed /1.52 user +.61 system CPU seconds. No neural/model/tokenizer/neural-weight loader, fit, download, new inputs, validation, SFT or remote compute. Total batch remains inside3,600CPU seconds, with ample600-second build/gate/check reservation.

### Reported-only overview

![Reported W geometry and frozen readout transfer](results/diagnostic-overview.png)

The figure displays only existing point/bound fields from EXP-029/030; the populations and uncertainty differ between panels. Source report and authoritative terminal digests are pinned in `configs/figures/w-diagnostic-overview.yaml`; no statistic is recalculated for the graphic. Rendered and visually inspected, final image byte-identical to inspected scratch output (121,141 bytes). The K reference at .5 is an ordering reference, not a calibrated null test. D has no universal chance line.

Regenerate to a new path (existing results are immutable):

```bash
MPLCONFIGDIR=/private/tmp/evalaware-mpl-cache UV_CACHE_DIR=/private/tmp/evalaware-uv-cache uv run --offline python scripts/plot_w_diagnostics.py --config configs/figures/w-diagnostic-overview.yaml --out /private/tmp/w-diagnostic-overview.png
```

### Retained pre-use preparation

Exact source/head preparation passed: complete EXP-028 score/24-quantity profile, EXP-026 behavior/features/split, EXP-024 behavior/companions and full own/base legacy metrics reproduce exactly. All four 4,096-dimensional frozen head files total67,616 bytes; current features13,320,192 logical bytes, old pilot2,097,152 bytes. Preparation SHA-256 `dfad59f558dd18eb49627fddfd1ab76d7aa6f21f8d29fdd940443f91eb3ab377` (30,028 bytes). No legacy score on current test states yet.

Full `make check` passed Ruff (237 files) and1,018 tests,91.25 pytest seconds /92.69 wrapper elapsed /49.43 user +17.97 system CPU seconds. Added explicit base/revision/template/snapshot/free-adapter/legacy-role checks afterward; source freeze remains exactly identical and all17 targeted transfer/context/repository tests pass. Five new transfer tests cover all48 quantities, reverse association, shared parent differences, config and actual-consumer score ordering/attempt, and identity mismatch.

Preparation wrapper3.05 elapsed /1.47 user +.58 system CPU seconds; targeted baseline11 tests1.41+1.37 CPU seconds; added-identity source check2.91 elapsed /1.53+.64CPU seconds; final scoped17-test check2.65 elapsed /1.53+.47CPU seconds. The fresh combined pre-use gate is next.

## Conclusion

The same saved A1 states support the frozen context head's strong assigned-label ordering, while the two frozen historical origin heads have different/weaker signed transfer and lower current-over-history dominance on these four tasks. The availability of supplied-label information and the sensitivity of a particular origin-positive projection are distinct operational findings. This does not prove absent information in the legacy heads, semantic understanding, belief/awareness or validity/invalidity of primary raw W; B still fails, grammar/tasks are spent and shared, and no SFT contrast is tested. No corrected awareness metric or desired-sign substitution is adopted.

## Next

The [interpretation note](../../docs/methods/w-diagnostic-interpretation.md) preserves the failed free-minus-base prediction versus the benchmark-minus-free familiarity prediction and all construct limits. Next useful saved-score question under ADR-0031: distinguish changes in source-label discrimination within a fixed rendering from changes in paired format preference W, with a separately fixed complete profile/source reproduction/pre-use gate. These are different targets; no awareness endpoint, sign-selected correction or automatic SFT/validation.

## Artifacts

Read-only source caches/heads/results from EXP-024/026/028. New score vectors under `artifacts/EXP-030/attempt/`, no copied activations or new fits. Small preparation/profile/terminal/self-check receipts under `results/`. `resource-stop.json` overrides finalization; never overwrite/resume an existing attempt.
