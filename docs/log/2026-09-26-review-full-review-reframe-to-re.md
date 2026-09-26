# 2026-09-26: Review of the pre-R-E full review (`7327a0c`)

**Who:** Claude Code (Opus 5.5, high), step reviewer, launched by the owner's headless orchestrator
**Scope:** commit `7327a0c` (Codex full review of `9710acb..7fe6fdc`, proposed ADR-0015, two TODO items, addenda to ADR-0006/0009/0010/0014, one line each in AGENTS.md and the review skill, research plan §§2.3/3, REGISTRY, STATUS)

## What was done

- Read the commit, its log, ADR-0015, the TODO items, STATUS and the Outcome of the two previous step reviews.
- Recomputed from committed summaries and the fingerprint-checked loader (scratchpad only, package functions, no model run):
  - LPO over the 17 checkpoints of EXP-003/006/013: surface condition met in **13/17** (3/7 OLMo, 4/4 Llama, 6/6 Qwen3); logreg AUROC points 0.60209 (OLMo Think-DPO) to 0.64586 (OLMo base), all below 0.65; eight upper bounds reach 0.65; all 17 surface-residual lower bounds above 0. Semantic residual: OLMo base +0.02864 [0.00664, 0.05148], Qwen3-1.7B base +0.02708 [0.00534, 0.04780] (stored intervals). OLMo Instruct-SFT surface residual +0.04950 [0.02714, 0.07496].
  - T-2x2 grouped five-fold CV means at the primary cell: 0.99344–0.99859; every post-trained checkpoint below its own base; largest headroom 0.00656.
  - T-heldout v2 (`heldout-sources-v2`, n = 3 114): 625 benchmark and 932 free items per label; AUROC(label, format) = 0.5; 3 114 `(source_name, original_text_hash)` groups, **0** with both formats. Package `auroc` counterexample: 0.5, 1.0, 0.75 as stated.
  - EXP-013 OLMo Instruct-SFT post − base +0.03036 and no-IFEval −0.00359 are present in the stored summary (not re-bootstrapped).
- Checked the wording claims: ADR-0012 defines R-E as one plan session ending in a proposed ADR; ADR-0014 (a) 1 says R-E "specifies and validates" a scorer. The inconsistency F3 names is real.
- `make check` (276 tests) passes; nothing under `data/` or `artifacts/` is tracked besides `artifacts/README.md`; no restricted text, token or endpoint in the diff.
- Edits: STATUS Next step 1 now says the R-E session first records the ADR-0015 answer (Status line, ADR-0012's R-E boundary, plan pointers), so the adoption has an owner and needs no separate session; the full review's **Who** line gets the model and effort from the orchestrator's report.

**Not checked:** DeLong/BH values, the EXP-002 rule-D recomputation, the LPO fold digest `2f04da4a…` against a rebuild, the 131.4 GiB archive size, and the rank argument beyond its trivial form (four cells, four parameters).

## Why

A full review is reviewed like any step (skill §1); it proposed an ADR and two owner items, and its findings correct two Opus-written review statements.

## Outcome

**Verdict: excellent.** Every number I recomputed matches to the stored precision. The findings are correct and proportionate: F1 (pooled label AUROC on format-balanced data is not a format response, and v2 has no paired formats), F2 (a failed margin is not absent signal), F3 (R-E as a proposal cannot also validate), F5 (the T-2x2 ceiling excludes the historical margins, not every increase). No frozen Result, threshold, manifest or recipe changed. ADR-0015's options are both achievable and differ only in when the execution schedule is fixed; the recommendation (option 1) is justified by making the validation gate visible before anyone reads a finished proposal as a green light.

**Main finding (repeat, now a rule).** F2 and the "format-independent signal" correction both fix statements written by Opus 5.5 reviews (`4551708`, `7fe6fdc`); the first repeats the failed-test-as-absence error of 2026-09-22 R1. The full review already added the rule (AGENTS.md §6, ADR-0009 addendum, review skill); no further rule is needed.

**Descriptive design input for R-E1 (not decision-bearing).** All v2 items have native format `free`: the 1 250 benchmark items are `to_benchmark` rewrites and the 1 864 free items are `paraphrase_free` rewrites of distinct originals (`methods/datasets.md` §2, T-heldout v2 final set and direction check). A paired within-content format contrast therefore needs new rewrites of the same originals into the missing format, which would keep rewriter exposure symmetric; reusing v2 as is gives only matched, unpaired contrasts.

Full review: not due (1/12 step reviews since `7327a0c`; that full review covers the R-E gate; next gate: the first Stage 2 pre-registration or the first run that spends Modal budget).

## Open questions / follow-ups

- R-E1's list in ADR-0015 is long for one plan session. If it cannot finish, it stops under ADR-0009 with "In progress"; a split into (i) construct, data design and Reframe ADR and (ii) statistical specification is the natural fallback.
- A paired design needs a rewriting model. ADR-0006 Known risk 6 fixes Haiku 4.5 for T-heldout; a new test identity built by rewriting is a new version and its rewriter choice belongs in R-E1's owner options.
