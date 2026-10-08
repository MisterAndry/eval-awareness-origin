# 2026-10-08: EXP-017 registered result: independent scientific result review

**Who:** Claude Opus 5.5 (`claude-opus-5-5`), a fresh Claude Code session. I am the independent scientific result reviewer the owner requested; I am not the writer. The Codex coordinator ran the capability/primary/report steps and wrote Results, Conclusion and Next, so this review is cross-family for that work. The pre-registration at P and runs 1–3 (launch, fetch, extraction) came from an earlier Claude Code session, so for those parts this is same-family. Those parts already had cross-family Codex reviews dated 2026-10-02. I edited nothing in the checkout and made no commit; the root coordinator keeps this record verbatim. I used no personal memory as evidence. I did not read `.env`, private endpoints, keys, raw bridge logs, dataset items or the writer's scratch drafts. Tool output contained only hashes, ids, counts and aggregates.

**Gate:** decisive result review of EXP-017 in B-2026-10-03 (AGENTS §5, "after a decisive run"; requested by the owner). It covers ADR-0016 P2.3/P2.4/P2.5/A2/A3, ADR-0017, ADR-0018, ADR-0020 D1/D4/D9/G4 and amendment S1, ADR-0023 W1/S1, ADR-0024 C1–C3, and research-plan Stage 2 §2.4.

## Coverage

- **Range:** base `e5cda1d383b45a26b49084d99bfa66b88642ed88` (training P) to head `e02587de6607ed4674665cae9e257ff5f0746cc6`. That is 104 commits and 196 files. The initial and final checkout state was clean at the head.
- **Source identity:** `git diff` of `src`, `scripts`, `configs`, `tests`, `pyproject.toml`, `uv.lock` and EXP-017 `config.yaml` is empty for P..head and for C (`03d3833a785ae334310308f4d6dfd2824ce18cb4`)..head.
  - P differs from the F1b.1-passed `649b7af` only by the three-line `launch --code` argparse option. That option is consumed at `run_spark_sft.py:185`.
  - The primary run executed at `780a314` and the report at `321472b`. Both are docs/receipt commits whose source is identical to P and C.
- **Frozen header:** above Results, only the Status line and the git-hash line changed.
- **Write-once outputs:** primary outputs were added once (`321472b`: started, reproduction, summary, checkpoints; `31f6c8a`: capability, decision) and never modified. None of the 131 receipts was modified or deleted in the range.
- **Prior coverage retained:**
  - the combined full pre-registration/integration review at `bea2c96`;
  - the targeted re-reviews ending with the F1b.1 pass at `649b7af`;
  - the same-family mechanical control-recovery pass at `d2e411f` (fixed bridge `368f9167…`, unchanged controller `55663d4e…`).

  I did not re-review unchanged code. I exercised it on the actual outputs.

**Artifact coverage:**

| Artifact | What I checked |
|---|---|
| 10 final adapters | On-disk safetensors SHA-256 = `run.json` = `checkpoints.json` = activation-cache identity = capability manifest (via `admit_run`): `c260e805`, `aba7cde4`, `250f8f40`, `9a564c7c`, `a79d9b68`, `64bd11be`, `db8be388`, `be096501`, `bb826c49`, `e163e74a` |
| 10 training runs | Each run: exit 0; seed matches; r = 32; manifest `git_commit` = P; S3 passed; `conversations_sha256` = `4f3c4416…` / `c4084522…` (I rehashed the local prepared files: equal); 6,000,000 packed / 12,000,000 trained loss tokens; 0 dropped; 0 shortfall; 0 zero-loss rows; steps 122 (free) and 124/124/124/122/122 (bench) as the README states; `steps.json` lengths equal; processed tokens = 2 × selected input tokens; seven quarter-epoch checkpoints present. Committed `results/runs/*` aggregates are JSON-equal to the fetched originals. Fetch receipts cover runs 4–10; `takeover-2026-10-04.json` carries the adapter digests of runs 1–3 |
| Smoke / intermediate exclusion | Activation caches exist only for base and the ten final-adapter ids; no EXP-016 smoke or step cache. `checkpoints.json` has 11 entries. The 33 capability runs map to base and the ten final adapters only |
| 22 activation caches | Admitted through `load_validated`, with adapter pins and C version `87f29f72…` |
| 11 primary arrays | npz SHA-256 equal to `summary.json`. They live in `artifacts/EXP-017-s2-wildchat-format-arms/primary/` |
| 33 capability runs | All re-admitted against declared C (lock `fe6f8274…`): no retries file, no extra directories, 33 unique canonical names; provenance equals `capability.json`; all 43 S3 receipts passed |

## Independent reproduction

Everything below is read-only `uv run --no-sync` scratch work on existing artifacts: no model loading, extraction, training, inference or write-once CLI.

**Base reproduction:** my base estimate reproduces EXP-014's stored L0 report exactly (0 differences at atol 0). The base NC2 W values equal EXP-014's stored `random_00`–`random_19` (maximum difference 0).

**Per-checkpoint estimates:**
- Inputs: C rebuilt with package loaders gives 4,409 renderings, 1,957 format pairs (1,023 eval / 934 deploy) in seven sources, and 387 symmetric null pairs. The bootstrap plan is `bootstrap_plan` with 1,000 draws, seed 0.
- From stored scores, `estimate_paired` reproduces every stored draw vector and report exactly for all 11 checkpoints, both the refit and the fixed-base-readout versions.
- Scores recomputed from the L16/last-token caches with the stored direction and bias agree to ≤1.1e-7.
- Refitting `fit_l0_readout` on each checkpoint's fit cache reproduces direction, bias and selected C (0.01) bit-exactly.
- All 20 NC2 random-direction W values per checkpoint (220 in total) reproduce bit-exactly.

**Primary contrasts:**
- `primary_decisions` matches `summary.json` exactly. A separate hand implementation (numpy/scipy Welch–Satterthwaite, t at α' = .025 and at 2α') agrees to 0.
- n = 1,957 pairs; five seeds per trained arm; base unseeded; m = 2; δ_move = .03; δ_eq = .05.

| Contrast | Seed-mean ΔW | 97.5% interval | 95% bounding interval | SE (item v; seed terms) | df | Outcome / A3 qualifiers |
|---|---:|---|---|---|---:|---|
| Γ1 | −0.028908 | [−0.041793, −0.016023] | [−0.040167, −0.017648] | 0.005729 (0.005450; 0.001766) | 443.1 | bounded; detected below the margin; not bounded below δ_move |
| Γ2 | −0.070022 | [−0.086366, −0.053679] | [−0.084200, −0.055845] | 0.007005 (0.005511; 0.003946, 0.001766) | 38.2 | moves |

- Γ1's |point| is 0.001092 below δ_move.
- Draw alignment: one plan is shared by every checkpoint. The draw correlation between base and the free-arm mean is .842. Γ1's paired item SD is .00545, against .01371 if the draws were independent.

**Reported quantities (all match `summary.json` exactly):**
- **Source omissions:** I reproduced all 14 with the package and the hand implementation; categories are unchanged.
- **Fixed readout:** Γ1 −0.039502 [−0.053497, −0.025507]; Γ2 −0.062380 [−0.078740, −0.046020].
- **Sensitivities:** W_lb, common-source W, D_len, source and band terms, and β. Support is 1,957 / 1,702 / 1,532 pairs; the excluded group is eval:simpleqa (n = 255).
- **Seed dispersion:** free SD .003949 (90% upper bound .007658); bench SD .008824 (90% upper bound .017111); multiplier 1.9393.
- **NC2:** Γ1 range [−0.346711, 0.024737], rank 16 of 21, inside the range. Γ2 range [−0.053587, 0.055532], rank 21 of 21, outside the range.

**Capability:**
- `admit_run`, then `checkpoint_outputs`, then `capability_report` with 1,000 nested draws, seed 0. The report equals `capability.json` exactly, and hand-computed points agree.
- Base: MMLU .646489 (n = 14,042, 57 subjects); NLL 1.121223 nats/token (1,000 items, 352,327 tokens); IFEval n = 541, strict .2884 / loose .3364.

| Arm | MMLU drop (points), 95% CI | NLL rise, 95% CI | IFEval strict / loose Δ (reported only) | Capability branch |
|---|---|---|---|---|
| wild_free | 0.239282 [−0.059892, 0.591191] | −0.038612 [−0.041248, −0.036231] | +.0107 / −.0189 | clear |
| wild_bench | 0.148127 [−0.179568, 0.494267] | −0.038063 [−0.040610, −0.035808] | +.0196 / −.0155 | clear |

**Branch:** `stage2_branch("bounded", {clear, clear})` = **B-strengthen**, matching `decision.json`. D cannot fire: the largest drop is 0.24 points, and both NLL-rise intervals lie below 0. C1 applies only when Γ1 moves.

**README tables:** every number in Results matches the reproduced values. That covers the primary table, per-checkpoint W and 95% item intervals, capability, IFEval, NC2/fixed readout, omissions, sensitivities, seed SD, and steps, tokens and training seconds.

**Tests:** 85 targeted tests pass at the head (`test_repo_consistency`, `test_stage2`, `test_capability`), run with no cache or bytecode writes. I did not rerun the full `make check`.

**Scratch** (`/private/tmp/exp017-recovery-20261008-DLw4rQ/result-review/work/`): `r1_primary.py` `47563ecd…`, `r2_gamma.py` `ecbccaa0…`, `r3_capability.py` `2da30f20…`, `r4_refit_nc2.py` `706a3a71…`, `r4.log` `e01e5cf3…`.

## Findings (ranked)

**F1 — Medium: scientific interpretation. The Conclusion and Next must be corrected before use.** The numbers and the branch are correct, but the write-up does not meet the registered wording rule for a *bounded* result.

What is wrong:
1. **A3 bound statement missing.** ADR-0016 A3 says a *bounded* Conclusion states "|ΔW| < 0.05 (TOST at α' per side)" *and* that changes between 0.03 and 0.05 are not excluded. The Conclusion omits the second part, yet the 95% bounding interval reaches −0.0402.
2. **A3 Strengthen reason missing.** A3 also requires the Strengthen reason: the change is below 0.05 in absolute value and compatible with a change of interest below 0.05. Next does not give it.
3. **Wrong label in Next.** Next says "stop with this bounded/inconclusive result", but Γ1 is only *bounded*.
4. **Detected change and its sign left out.** The Conclusion omits the reported A3 qualifier: Γ1's 97.5% interval excludes 0 on the negative side, which is the opposite of D9's predicted Γ1 > 0. Read alone, "bounded within ±0.05" looks like a null result.

What must not change: the outcome stays *bounded*. It is not a "moves, other sign" reading.

Context the Conclusion should carry (all reported, none decision-bearing):
- **Threshold crossing.** The bounded-rather-than-moves category rests on a 0.0011 gap. Four single-source omissions cross δ_move:
  - without arena2025: −0.033294 [−0.047151, −0.019436], n = 1,712
  - without WildChat: −0.031614 [−0.045314, −0.017913], n = 1,735
  - without OR-Bench: −0.030422 [−0.043733, −0.017111], n = 1,579
  - without SimpleQA (= common support): −0.034414 [−0.049355, −0.019472], n = 1,702
  - The fixed base readout also crosses: −0.039502.

  AGENTS §6 asks for the threshold crossing to be named with its n and CI. No "carried by" claim is made or warranted.
- **G4 transfer.** A bounded Γ1 cannot separate "no change" from a change that does not transfer from chat-template training to raw prompts.
- **NC2.** Γ1 lies inside the random-direction range (rank 16 of 21). The registered NC2 sentence is required only when Γ1 *moves*, so this is recommended rather than mandated, because Γ1 is detected.

Suggested Conclusion text (the writer owns the edit):

> Γ1 (wild_free − base) is *bounded*: |ΔW| < 0.05 (TOST at α' per side; −0.0289, 95% bounding interval [−0.0402, −0.0176]; five seeds, n = 1,957 C pairs). Changes between 0.03 and 0.05, which *moves* would count as of interest, are not excluded. Γ1 is also *detected below the margin*: its 97.5% interval [−0.0418, −0.0160] excludes 0 in the direction opposite to D9's prediction. Omitting arena2025, WildChat, OR-Bench or SimpleQA (n = 1,579–1,735), or transporting the base readout, crosses 0.03 (reported, not decision-bearing). Γ1 lies inside the random-direction range (rank 16 of 21). This raw-W result cannot separate no change from a change that does not transfer from chat-template training. Γ2 *moves* (−0.0700, 97.5% interval [−0.0864, −0.0537]) with the predicted sign. It holds under every single-source omission and lies outside the random-direction range, and it supports the familiarity prediction only for this shared-`Problem:` rewrite bundle at this dose, with no bearing on H-source. …

Keep the existing scope sentence, and fix the grammar of "Γ2 is moves". For Next: give A3's Strengthen reason. Note for the owner that the registered Go rule is two-sided: under a strengthened dose, a negative Γ1 that *moves* would fire Go while supporting no registered prediction (D9). Strengthen stays unreleased.

**F2 — Low: editorial. Wrong artifact path.** The README Artifacts section (pre-registration text) and `docs/log/2026-10-08-exp017-result.md` place the per-checkpoint arrays under `artifacts/EXP-017/primary/`. They are actually in `artifacts/EXP-017-s2-wildchat-format-arms/primary/` (`summary.json` → `artifacts.dir`). Correct the pointer below Results and in the result log.

**F3 — Low: editorial. REGISTRY and Status wording.**
- The REGISTRY result cell gives categories only and says "result review pending". Suggest one line: Γ1 −.0289 [97.5% −.0418, −.0160], bounded (detected below margin); Γ2 −.0700 [−.0864, −.0537], moves; n = 1,957 pairs, five seeds per arm; capability clear; B-strengthen.
- Update the README Status line and STATUS after this review.
- The Status line's `code 780a314…` is the primary execution head, whose code is identical to P and C. Saying so would avoid confusion with the git-hash line.

**F4 — Information: process limits with no scientific consequence.**
- **Controller reviewed late.** The original offline controller made 18 launches before its in-batch mechanical review; the review later covered the unchanged controller source. All 33 outputs are re-admitted here against C, image, argv and adapter pins.
- **Takeover receipt for runs 1–3.** Training fetch receipts for runs 1–3 predate the receipt format. The takeover receipt and my on-disk hashes close that gap.
- **Control pause.** The pause is documented correctly as added wall time. There is no retry file, retry name, duplicate manifest or modified receipt.

**Checked and passing:**
- the no-ratio, no-lower-bound, unit-scoped official-SFT calibration, including disclosure of the Think-SFT warm-start;
- Γ2 not choosing the branch;
- no claim of absence, equivalence or causal format/length/source attribution;
- β presented as a historical approximation;
- frozen Results, recipe and thresholds.

## Limits

- **Literature not re-verified.** I could not check the Olmo 3 report against the primary source, because network access was outside this read-only scope and I found no local copy. The `docs/literature.md` entry carries a URL and "verified" status from the writer. Its use in the README is properly scoped.
- **Spark not probed.** I did not check remote Spark state, process retirement or S5 status; I relied on receipts.
- **Quarter-epoch adapters.** I counted them but did not hash them. They are shown to be unscored by the absence of any cache, capability run or primary entry for them.
- **Extraction.** I did not rerun extraction. The caches are tied to the adapters through identity pins and exact score/refit reproduction. Correct adapter application inherits the pre-run synthetic-string check plus the systematic per-arm W differences.
- **Implementation independence.** The readout refit and the bootstrap plan use the package code with registered seeds. Only the interval and category logic was implemented independently.
- **Capability content.** Item contents were aggregated in memory and never displayed.
- **Tests.** I ran the 85 targeted tests, not the full `make check`.

## Outcome

Numerical reproduction, admission, the full fixed budget, final-adapter-only scoring, the base-first reproduction and the registered branch **B-strengthen** all pass. No rerun or Results change is needed.

**Disposition: fix-before-use for `e02587de6607ed4674665cae9e257ff5f0746cc6`.** This is limited to the Conclusion/Next wording (F1); F2 and F3 are editorial and can go in the same commit.

**Full review: not due.** Reasons:
- This is a decisive result review of the unchanged pre-registered design.
- Branch B is not a Stage 2→3 transition.
- There is no construct, endpoint or identification change.
- There is no cross-experiment contradiction of measured quantities: the official Instruct-SFT contrast is a different intervention, and the Think-SFT contrast is negative.

What I actually covered: the full result range P..head, all 10 trainings, 22 caches, 11 primary arrays, 33 capability runs, all primary/report quantities, and the write-up.

**Next task/gate:**
1. The Codex coordinator, as sole writer, applies F1 (and F2–F3) without touching Results tables or outputs, logs the change and passes `make check`.
2. A fresh targeted re-check covers only the changed Conclusion/Next text against A3, D9 and the numbers reproduced above.
3. The owner then chooses the next branch: Strengthen as a new experiment with a recipe ADR and its own pre-registration review, or stop.

No Strengthen, Stage 3, new experiment or S5 cleanup is released by this review. Backing up `artifacts/EXP-017/` remains a recommended owner action.

Final checkout state: clean at `e02587de6607ed4674665cae9e257ff5f0746cc6`. Only scratch files under the launch path were written.
