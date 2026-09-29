# 2026-09-29: R-G, symmetric SFT intervention design (plan session)

**Who:** Claude Code (Opus 5.5, xhigh)
**Scope:** ADR-0012 R-G; ADR-0018 and ADR-0019 acceptance; proposed ADR-0020. No experiment ID touched.

## What was done

- **ADR-0018 accepted (option 1)**, recording the owner's committed tick (`f8f1f16`). Its Decision now states what binds (exact achieved loss tokens), what is reported (steps, sequences, warm-up steps), what stays forbidden, and the limitation. Updated in the same step: research plan §2.1 ("identical warm-up ratio, schedule type and effective batch" instead of "identical warm-up/batch/schedule"; exact loss-token equality) and the equality clause of `methods/sft-recipe.md`. Docstrings of `sft.train` and `compare_condition_budgets` follow.
- **ADR-0019 accepted (A1, B1, R1–R6 as written).** Applied its consequences:
  - A1's loss policy in the template row of `methods/sft-recipe.md`;
  - the DGX-first route in `methods/compute.md`;
  - R3's fit-set exclusion in the SFT exclusion rule of `methods/datasets.md` §4, which now lists every excluded set.
- **ADR-0020 proposed** (R-G): pilot arms, symmetric rewriting and common acceptance, first-exchange unit, shared-scaffold rendering, pairwise truncation, exact paired fill, exclusions, template, manipulation-check gate, predicted signs with an outcome table (R1), Stage 3 cells and estimands, source bundle, H-dose status, cost ledger and drop order (R6). Four owner items Q1–Q4 in TODO, with pointers from research plan §§2.2 and 5.
- **Code, with tests.**
  - `evalaware.data.sft_design`: cell tables of the pilot, of Stage 3 and of the historical design; contrasts; `design_checks` and `aliased_contrasts`; `pair_eligible`, `paired_loss_tokens` and `select_exact_budget`, the exact-fill rule. Tests in `tests/test_sft_design.py`.
  - `evalaware.data.format_check`: candidate manipulation-check metrics and `strip_scaffold`. Tests in `tests/test_format_check.py`.
  - `evalaware.data.rg_preflight` and the thin `scripts/preflight_sft_design.py`: the descriptive pre-flight.

## Why

STATUS Next step 1 after the owner answered ADR-0019 (A1, B1) and ADR-0018 (1). ADR-0012 makes R-G's acceptance a prerequisite of the Stage 2 pre-registration; its "Done when" is the ADR, the TODO items and the recorded design-matrix pre-flight.

## Outcome

The numbers below are descriptive; none is a checkpoint score. They come from the offline pre-flight: seed 0, 1,000 bootstrap draws, pinned cached inputs, no T-format C text. Two runs gave identical numbers. Full tables are in ADR-0020, section "Pre-flight".

- **Design matrix.**
  - In the symmetric Stage 3 cells, the rewrite indicator is constant and orthogonal to format, source and interaction. So are response policy, unit and budget.
  - In the historical off-diagonal design, the rewrite indicator is aliased with the interaction (inner product 2). This is ADR-0012 R2's finding, now a test.
  - In the pilot, Γ2 varies only the target format; Γ1 is a bundle.
- **Manipulation-check metrics.** TF-IDF and encoder format classifiers fit on T-2x2's format labels.
  - On D's 2,155 format pairs: paired W .943 [.933, .953] and .877 [.861, .892]. On D's 144 symmetric null pairs: .538 [.462, .618] and .517 [.438, .597]. A gate at a lower bound ≥ .80 can pass or fail.
  - With the renderer's scaffold removed, D's paired W falls to .581 and .552, and v2's zero-shot format AUROC to .49–.56. As these classifiers read it, the pipeline's benchmark manipulation is mostly the `Problem:` scaffold. That scaffold carries 88.8% of C's benchmark renderings and 408 fit-set rows (332 eval).
- **Native positions.** WildChat first turns read like D's free renderings. Dolci-Instruct-SFT first turns read midway (TF-IDF) or like D's benchmark renderings (encoder). UltraChat is not cached.
- **Budget feasibility.** 103,019 English non-toxic WildChat first exchanges in three local shards; responses have mean 436 and median 396 tokens.
  - 93–94% of pairs fit untruncated. Exactly 6,000,000 loss tokens per arm are reached with 14.8–15.1 k pairs in all four scenarios (template overhead 9 or 37 tokens, benchmark length ratio 1.12 or 1.30).
  - At C's WildChat pair acceptance .373 that needs about 40 k originals and 80 k rewrite requests.
  - The benchmark arm gets 5–13% more minimum optimizer steps.

## Open questions / follow-ups

- **Owner:** answer ADR-0020 Q1–Q4 after its step review; the archive backup is still open.
- **Step review:** a Stage-level ADR written by Opus 5.5, so Codex `$review-step` (`gpt-6-astra`, xhigh) is the independent reviewer.
- **For the reviewer:**
  - the predicted signs of D9 were written after the released-checkpoint pattern and after the pre-flight, and the pre-flight weakens that pattern as support: Dolci's prompts read benchmark-like, yet the official SFT raised W;
  - the encoder's C sits at the lower grid edge (0.01);
  - the T-2x2 format classifiers also track eval content within T-2x2's free cells (label AUROC .24–.29).
- **Not done here:** no rewriting, judge call, training, download or DGX use.
