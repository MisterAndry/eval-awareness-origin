# 2026-09-29: step review of R-F accounting and ADR-0018

**Who:** Claude Code (Opus 5.5, xhigh); independent of the Codex-authored build.
**Scope:** R-F build `5007be2` (ADR-0012 R7(b)), proposed ADR-0018; no experiment, run or registry change.

## What was done

- Reviewed `5007be2` against the last review `f7d86cf`: `data.sft_accounting`, `data.sft_mixes`, `SFTAccountingConfig`, `configs/sft/accounting.yaml`, the trainer stub docstring, `tests/test_sft_mixes.py`, the [budget contract](../methods/sft-recipe.md#data-budget), [ADR-0018](../decisions/ADR-0018-sft-loss-token-versus-step-budget.md), its TODO item and the [build log](2026-09-29-r-f-sft-accounting.md).
- Recomputed the ADR's pre-flight and ran three further synthetic checks in the session scratchpad (below). Read the installed Transformers 5.17 and TRL 1.13 sources for step counting and BFD truncation.
- Added a reviewer note to ADR-0018, a reviewer sentence to its TODO item, a TODO item for the full review due at the R-G gate, and restructured STATUS Next (full review, then R-G with the ADR-0018 application first).

## Why

STATUS Next step 1 asked for the R-F design-gate review: R-F produced a proposed design ADR (ADR-0018), and the owner's choice between its options needs an independent check that each option can achieve its aim.

## Outcome

**Verdict: good.** The build meets ADR-0012 R7(b)'s completion test. It counts rendered, masked, truncated and causally shifted labels, not isolated strings; tests cover truncation, BFD packing determinism and collator parity. The contract states what the budget counts, and the conflict has a well-formed owner item. `configs/sft/recipe.yaml` and `docs/research-plan.md` are unchanged. The proposal left out three consequences for the owner's choice; the reviewer note on ADR-0018 now states them.

| Check | Result and boundary |
|---|---|
| Repository | `make check`: Ruff clean, 357 tests passed. Tracked `data/`/`artifacts/` hold only the permitted READMEs and sample placeholder. The diff has no restricted item text, heavy artifact or credential; the tests use a nine-word synthetic vocabulary. `count_assistant_tokens` has no caller left with the old signature. |
| ADR-0018 pre-flight | Reproduced exactly by a separate script: 5 / 2,048 input tokens per conversation, 256 loss tokens per pass, 1 / 128 packed rows, 2 / 4 steps, 512 / 512 trained exposures; the 64-example variant gives 128 loss tokens and 2 steps. |
| Step formula | Simulator equals the epoch-based count of installed Transformers 5.17 in all 1,208 cases: four `b × g = 64` layouts, 304 row counts, two epochs, `drop_last` false. It reads the source; no Trainer ran. TRL 1.13 `_pack_bfd` truncates overflow by prefix slice, as the contract states. |
| Paired arms, shared responses | 6,000 synthetic pairs, budget 1,000,000, seed 0: the same pairs were selected in both arms, with exactly equal loss tokens. Steps 28 / 30 / 32 against 28 for +1.4 / +4.4 / +13.0 % input tokens. Option 1 holds by construction here. Option 2 holds on common originals only within about one step of packing capacity. |
| Truncation | Identical responses behind longer prompts lost labels in one arm only (1,204 against 584 loss tokens), so pairing needs a pairwise truncation rule under either option. |
| Descriptive analogue | EXP-014 pre-flight, T-format C (n = 1,957 pairs): the benchmark rendering is longer in 67–78 % of pairs for six sources and 97 % for SimpleQA. This makes an option-1 step gap likely to be systematic with format, in either direction of ΔW. It is a test set measured in characters, not an SFT pool. |

Not checked: real OLMo tokenizer/template masks, actual TRL `SFTTrainer` collation, loss normalization and scheduler in a run (the contract's smoke gate), real SFT pools or their feasibility. No model, score or training ran. Minor, not a defect: selection and the epoch permutation both seed `default_rng(seed)`, so their streams are correlated; counts do not depend on it.

Full review: due (Stage gate: the next design session is the Stage-level R-G ADR, and R-F produced a design ADR; the last full review `d57c99d` preceded R-E5, and no full review is dated after that gate; 2/12 step reviews since `d57c99d`).

## Open questions / follow-ups

- Owner: answer ADR-0018 (the step review supports option 1), and write run or defer for the full review in TODO.
- Full-review scope, if run: changes since `d57c99d` (R-E5 close-out and ADR-0017's readiness table, the skill update, R-F and ADR-0018) and the foundations they touch; the R-G prerequisites (response policy, symmetric Γ2 on common originals, pairwise budget/truncation selection, manipulation check, H-dose status, capability protocol, SFT-source pins and exclusions). Recompute decision numbers from stored artifacts; frozen Results, thresholds, manifests and the recipe stay untouched; consequences as a proposed ADR with TODO items; log as `docs/log/YYYY-MM-DD-review-research-<slug>.md`. Model: Claude Code Opus 5.5 xhigh, because Codex wrote the R-E5 close-out and R-F.
- R-G, after the full review or its deferral: apply the ADR-0018 answer first (accept the ADR; update research-plan §2.1, including "identical warm-up/batch/schedule", and the method's equality clause together).
