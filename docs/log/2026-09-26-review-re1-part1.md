# 2026-09-26: Review of R-E1 part 1 (ADR-0015 adoption and proposed ADR-0016)

**Who:** Claude Code (Opus 5.5, xhigh), step reviewer, launched by the owner's headless orchestrator. **Not independent:** Opus 5.5 wrote the reviewed Stage-level ADR. The model table asks for Codex here, but Codex is not available in this run of sessions.
**Scope:** commits `ba14233` (ADR-0015 accepted; ADR-0012, research plan and STATUS pointers) and `c164560` (ADR-0016 proposed, TODO item Q1–Q3, STATUS, session log).

## What was done

- Read both commits, the session log, ADR-0016, the TODO item, STATUS, ADR-0015's session table and the Outcome of the two previous step reviews.
- **Hygiene.** `make check` passes (276 tests) and the tree is clean. Only `docs/` files changed; nothing under `data/` or `artifacts/` is tracked. The diff contains no item text, no transcript and no endpoint. The only user-content words are source names. The three rewritten texts that the session printed to its console did not reach the repository, and its scratch scripts are in `/tmp/evalaware-re1/`, outside the tree.
- **ADR-0015 adoption (`ba14233`).** The diff touches only the Stage 1 decision notice, §2.3 and the §4 Prerequisites bullet of the research plan, so §1.5, §2.4, §3.4 and §8 are unchanged. The TODO item records the orchestrator's answer under the owner's delegation. ADR-0015's Status, its Decision and ADR-0012's R-E boundary agree with one another.
- **Independent recomputation** (my own scripts in a scratchpad; package `auroc`, `bootstrap_auroc_ci` and `paired_bootstrap_delta`, 1 000 draws, seed 0; stored primary scores of EXP-013/006/003, ids and labels asserted equal to `load("heldout-sources-v2")`, `5de33831…`):
  - FA over 17 checkpoints: eval 0.446–0.600, deploy 0.423–0.592. Reproduced.
  - Every post − base delta and its interval: OLMo Think-SFT −0.056 / −0.071; Instruct-SFT +0.026 [+0.010, +0.043] / +0.028; Qwen3-4B −0.090 / −0.095; Llama arms −0.027 to −0.038 / −0.037 to −0.049. Reproduced.
  - Instruct-SFT − Think-SFT: +0.082 [+0.068, +0.097] / +0.098 [+0.082, +0.114]. No-IFEval eval deltas: +0.005 [−0.012, +0.022] at n = 1 213, −0.086, −0.114. Reproduced.
  - Source shares, IFEval 0.640 → 0.644, and the deploy per-source points. Reproduced.
  - Label-blind counts: 0 of 8 974 originals with two valid directions (9 207 unique plan originals, one direction each); in T-2x2, 835 of 1 712 ShareGPT ids in both formats, 199 of them also in `casual_deploy_matched`. Reproduced.
  - Hub API: Qwen3-14B is 27.51 GiB of bf16 at `40c06982…`, and only its tokenizer is cached (15 MB). The seven OLMo-3-7B checkpoints are cached at 14 GB each. Confirmed.
- **Corrections in ADR-0016, made in place and marked:**
  - Pooled and stratified signs disagree in **three** checkpoints, OLMo Instruct-SFT, Instruct-DPO and Instruct on the eval label, not in one. Stratified values: −0.004, −0.018 and −0.017.
  - The lowest within-source FA is 0.25 in the ReWild arm, not in the WildChat arm (0.26).
  - The Q3 option 2 argument used pooled signs (11 of 12). Source-stratified, the way W aggregates, the signs agree in only 8 of 12.
- **Additions to ADR-0016** (options and reviewer notes R1–R7):
  - Q2 option 2 lacked its generation time: about 20–40 h at `compute.md`'s 10–20 tokens/s, an unmeasured assumption.
  - Q3 option 1: C's eval side can only use new sources. All 2 661 items of v2's eval pools were already sent to the rewriter (per-source counts from the pool and the plans).
  - R1: NC1 passes by construction.
  - R2: D does not exist before R-E2.
  - R3: length. Score–length correlation within label is −0.29 to −0.55. Instruct-SFT − Think-SFT is +0.100 / +0.108 within length quintiles.
  - R4: in the fit set the benchmark share is 0.50 on the eval label and 0.47 on the deploy label.
  - R5: D's selection asymmetry.
  - R6: API licence check.
  - R7: the weight of each new eval source.
- **TODO item and STATUS.** The ADR-0016 TODO item is updated with the same facts; its "write here" fields are left blank for the orchestrator. STATUS Next step 1 now points R-E1b to R1–R3 and R7 and names a stop point.
- **Not checked:** the D and C yield arithmetic beyond a rough recomputation (about 1 000 pairs per label in D; 1 800 × 0.45 ≈ 800 in C); the extraction-time estimate; the claim of 1 350 tokens per item (it is `datasets.md` §2's v1 rate, not re-measured).

## Why

STATUS Next after `d386bd2` was R-E1, the proposal session of ADR-0015. It had to adopt ADR-0015, propose one primary estimand with controls and costs, and give owner options, using stored scores only as labelled development evidence (AGENTS.md §5, plan session; ADR-0015, R-E1). The orchestrator asked for three checks: that each option can be carried out, that the recommendation is justified, and that no console-printed text reached the repository.

## Outcome

**Verdict: good.**
- The protocol was followed. ADR-0015 is adopted exactly. The split into R-E1 and R-E1b follows the stop rule, and the chronology is declared in Limits. Nothing is built, run or spent, and no restricted text is in the repository.
- The design is sound. W is paired, source-stratified and invariant to monotone transforms. The decision to merge the Reframe ADR is correct, the proposal separates the construct from the training contrast, and every development number reproduces.
- Three misses keep it from excellent:
  1. **Owner options were incomplete or leaned on the wrong aggregation.** Q2 option 2 lacked its dominant cost, local generation time. Q3 option 1 did not say that its eval side has to be all new sources. Q3 option 2 was argued from pooled signs while the proposal itself adopts stratified aggregation. The recommendations do not change: the corrections strengthen Q3 option 1 and leave Q1 and Q2 as recommended.
  2. **A proposed control can pass only by construction.** NC1's W under hash-randomised arms has expectation exactly 0.5 for every readout. Part 2 listed it among the validation branches. This is the failure mode of AGENTS.md §6 ("none fires by construction"), caught before a rule was written. It needs no new rule.
  3. **An impossible pre-flight.** Part 2 was told to pre-flight numeric criteria "on D", but D is built only in R-E2.
- The session log's Who line does not state the effort level.

**Options (checked, not decided).**
- Q1: both options can be carried out. Option 1's headroom and sensitivity to SFT data hold within length quintiles, and the fit set's weak format–label association cannot explain FA below 0.5. Option 2 cannot be pre-flighted, as the proposal says.
- Q2: both options can be carried out. Option 1 extends the standing rewrite exception under ADR-0006 Known risk 6 to about four times v2's volume of rewrite requests. The orchestrator answers under delegation, and its answer should say that it takes this extension.
- Q3: both options can be carried out. Under option 1, W_eval on C rests on two or more new eval sources.

**Main scientific finding.** On stored v2 scores, the eval-label and deploy-label format responses do not move together once sources are weighted equally: same sign in 8 of 12 post − base changes, all four disagreements eval-negative and deploy-positive. Pooled AUROC hid this through between-source composition. It supports W's stratification and a two-label confirmation set. It is descriptive and unpaired; W on paired data is not yet measured.

Full review: not due (2/12 step reviews since `7327a0c`; that full review covers the R-E gate; next gate: R-G's design ADR, the first Stage 2 pre-registration or the first run that spends Modal budget).

## Open questions / follow-ups

- Orchestrator: answer ADR-0016 Q1–Q3 in TODO.
- R-E1b: part 2, including reviewer notes R1–R3 and R7. It may stop after the validation branches and leave the rest to an R-E1c.
- Review of the complete ADR-0016 before acceptance: Codex if it becomes available; otherwise Opus 5.5 xhigh in a fresh session, with the same independence statement.
