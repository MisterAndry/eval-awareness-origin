# 2026-10-08: EXP-017 result-wording repair: targeted independent re-check

**Who:** Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh, in a fresh Claude Code session. I am the independent scientific re-checker the owner authorised for the EXP-017 result-wording repair in B-2026-10-03. The Codex coordinator wrote the repair (`6e9f194`), so this check of that wording is cross-family. The F1–F3 findings and the suggested text came from an earlier Claude Opus review. To keep this check independent of that suggestion, I tested the repaired wording directly against ADR-0016 A3, ADR-0020 D9/G4 and AGENTS §6.

I edited nothing in the checkout, staged nothing and made no commit; the root keeps this record verbatim. I used no personal memory, inherited chat, writer scratch drafts or other agents. I did not read `.env`, keys, endpoints, raw controller logs, served model ids or restricted item contents. I ran no training, inference, extraction, model scoring or new data read.

**Gate:** targeted re-check of the changed risks after the decisive result review (`docs/log/2026-10-08-review-exp017-result.md`), which gave fix-before-use at `e02587d`. In scope:
- F1: scientific wording against ADR-0016 A3, ADR-0020 D9/G4 and AGENTS §6;
- F2: the artifact pointer (editorial);
- F3: the Status/REGISTRY wording (editorial).

The prior review's numerical reproduction, admission, tests, unchanged code and branch coverage keep their pass and were not redone.

## Coverage

- **Repair range:** old head `e02587de6607ed4674665cae9e257ff5f0746cc6` to head `6e9f19431557945f74f0fa83c5128f8d3dad1188`. This is one commit, "docs: repair EXP-017 bounded-result interpretation", touching 7 files.
- **Immutability range:** `e5cda1d383b45a26b49084d99bfa66b88642ed88` (P) to `6e9f19431557945f74f0fa83c5128f8d3dad1188`, 105 commits.
- **Checkout state:** initial tree `cfc576391a71a85a4a0c9f3476595c52324a3d41`, clean at the head. Final tree is the same, clean at the head.
- **Files read:**
  - the full repair diff;
  - EXP-017 README: frozen header, Results, Conclusion, Next, Artifacts, Status line;
  - REGISTRY row; STATUS; the batch-log repair entry;
  - the decisive record `docs/log/2026-10-08-exp017-result.md`;
  - the copied prior review and the new receipt `results/receipts/result-review-2026-10-08.json`;
  - ADR-0016 §P2.3 margins/outcomes and addendum A1–A3; ADR-0017 (supersedes A1); ADR-0020 D9/G4; research plan §2.4 (B) and §8.
- **Saved outputs read:** `results/primary/summary.json` and `results/primary/decision.json`.

## Verification

### Immutability (P..head and old head..head)

- **Source unchanged.** `git diff` of `src`, `scripts`, `configs`, `tests`, `pyproject.toml`, `uv.lock`, `Makefile` and EXP-017 `config.yaml` is empty for:
  - P..head;
  - C (`03d3833…`)..head;
  - old head..head;
  - P..`780a314` (the primary execution head).

  The recipe, thresholds and rules are therefore unchanged.
- **Results unchanged.** Under `results/`, old head..head adds only the new receipt `result-review-2026-10-08.json`. No file in `results/` was modified, deleted or renamed over P..head.
- **Frozen header unchanged except permitted lines.** Above `## Results`, only the Status line and the git-hash line differ from P; between old head and head, only the Status line changed. The Results body is byte-identical between old head and head.
- **Prior review copied verbatim.** The copied review has SHA-256 `e30119a3…727d`, which equals `review_sha256` in the receipt and the hash in the batch-log entry. The receipt holds no secret, endpoint or served id; `model_alias` is the client alias `opus`.

### Numbers newly copied into prose

Scratch script `w1_prose_numbers.py`, SHA-256 `f6db6dd4…328ae`.

**Primary contrasts.** Every number matches `summary.json` to six decimals and matches the unchanged Results tables.

| Contrast | Seed-mean ΔW | 97.5% interval | 95% bounding interval | Category |
|---|---:|---|---|---|
| Γ1 | −0.028908 | [−0.041793, −0.016023] | [−0.040167, −0.017648] | bounded |
| Γ2 | −0.070022 | [−0.086366, −0.053679] | [−0.084200, −0.055845] | moves |

- Γ1 flags: `detected_below_margin` True, `bounded_below_move_margin` False. Its gap to .03 is 0.001092.
- Five seeds per arm (0–4); n = 1,957 pairs.
- I recomputed both intervals from the saved point, SE and df with scipy t quantiles (Γ1 df 443.1; Γ2 df 38.2). The difference from the saved values is 0.

**TOST at α' = .025 per side.** For Γ1 the one-sided p-values are 1.3e-4 against Δ ≤ −.05 and 1.8e-36 against Δ ≥ .05. The 95% interval lies inside (−.05, .05) but not inside (−.03, .03); its lower bound −0.0402 is below −.03. So the .03–.05 range is genuinely not excluded, and the "bounded below δ_move" qualifier is correctly absent.

**Γ1 omissions that cross .03** (category on the reduced support: moves; five seeds; 97.5% intervals):

| Omitted source | ΔW | 97.5% interval | Retained pairs |
|---|---:|---|---:|
| arena2025 | −0.033294 | [−0.047151, −0.019436] | 1,712 |
| wildchat | −0.031614 | [−0.045314, −0.017913] | 1,735 |
| or_bench_hard_1k | −0.030422 | [−0.043733, −0.017111] | 1,579 |
| simpleqa | −0.034414 | [−0.049355, −0.019472] | 1,702 |

- **Omissions that do not cross:** arena (−0.025299), oasst2 (−0.025424) and longfact (−0.021887) stay bounded with "detected below the margin".
- **Retained-pair counts are internally consistent.** The omitted counts sum to the deploy and eval totals: 250 + 245 + 217 + 222 = 934, and 390 + 378 + 255 = 1,023. SimpleQA's 255 equals `sensitivities.support.excluded.pairs`.

**Fixed base readout.** Γ1 −0.039502 [−0.053497, −0.025507], 97.5% interval; its saved category is moves.

**NC2.**
- Γ1: range [−0.346711, 0.024737], rank 16 of 21, inside the range.
- Γ2: range [−0.053587, 0.055532], rank 21 of 21, outside the range.

**Γ2 omissions.** All seven are moves (ΔW from −0.048326 to −0.087986), which supports "retains that category under every single-source omission".

**Branch.** `decision.json` gives outcomes bounded/moves, capability clear/clear, branch `B-strengthen`.

**REGISTRY rounding.** The row (−.0289 [−.0418, −.0160]; −.0700 [−.0864, −.0537]) rounds the saved values correctly.

### F1 wording (pass)

- **A3 bound.** The Conclusion states "|ΔW| < 0.05 (TOST at α' = .025 per side …)" with the 95% bounding interval, n, five seeds and frozen C. It states verbatim that "changes between 0.03 and 0.05, which *moves* would count as of interest, are not excluded". It contains no "no change", "no effect", "equivalent" or "no change of interest", and keeps "does not establish absent awareness or absence of every training effect".
- **Detected change.** Γ1 is stated as *detected below the margin*: its 97.5% interval excludes 0 on the negative side, opposite to D9's predicted Γ1 > 0. It is not relabelled as *moves*, and it is not given D9's "moves, other sign" reading. The outcome stays *bounded*.
- **Threshold crossings (AGENTS §6).**
  - The four crossing omissions and the fixed readout are each given with n, a 97.5% interval and five seeds.
  - They are labelled "reported, not decision-bearing".
  - There is no "carried by" claim, and no subset is called a cause.
- **NC2.** It is reported with its rank, and "neither diagnostic changes the registered outcome" is consistent with A2 (NC2 is not a trigger).
- **G4.** The Conclusion states the registered raw/chat transfer ambiguity for the bounded category, and keeps the raw/template/refitted-readout scope sentence.
- **Γ2 reading.** Γ2 *moves* with the predicted sign. It is read only as "consistent with D9's familiarity prediction for this shared-`Problem:` rewrite bundle at this dose", which is within D4's scope and weaker than the D9 table's "supports".
  - It makes no H-source or source-contrast claim.
  - It makes no causal claim about length, consistent with ADR-0017 superseding A1's attribution tests (Γ1/Γ2 D_len intervals exclude 0 but are descriptive).
  - Γ2 does not choose the branch.
- **Next.**
  - It gives A3's Strengthen reason verbatim.
  - It uses only the observed *bounded* category; "bounded/inconclusive" is removed.
  - The Strengthen option requires a new experiment with a recipe ADR and its own pre-registration review.
  - It carries the two-sided-Go sign caveat, matching D9's row "moves, other sign".
  - It says "No strengthening run is released here"; together with the Results statement ("no next experiment is released by these results") and STATUS, this means no automatic recipe change, new experiment or Stage 3 release.

### F2 pointer (pass)

The README Artifacts section and the decisive record now give `artifacts/EXP-017-s2-wildchat-format-arms/primary/`. This equals `ARTIFACTS_DIR` (default `artifacts/`, `src/evalaware/utils/paths.py:25`) joined with `summary.artifacts.dir` = `EXP-017-s2-wildchat-format-arms/primary`, which is written by `src/evalaware/probes/stage2.py:529`.

- The directory exists and lists the 11 `.npz` names keyed in `summary.artifacts.sha256`. I listed them but did not re-hash them; the prior review matched their hashes.
- `artifacts/EXP-017/primary` does not exist, and no repository pointer to it remains outside the quoted prior review.

### F3 wording (pass)

- **README Status line:** "done, branch B-strengthen (run 2026-10-08, code 780a314…); primary execution code is identical to P/C; targeted result-wording re-check is pending". This is accurate: the P..`780a314` source diff is empty.
- **Decisive record:** names the primary execution head `780a314` and the report execution head `321472b`.
- **Pending review stated honestly:**
  - README: "targeted result-wording re-check is pending";
  - REGISTRY: "(wording re-check pending)";
  - STATUS In progress: "targeted wording re-check next, then verified S5 cleanup and owner choice … batch not done";
  - batch log: "Disposition: targeted re-check; batch not done".

### Checks

- `tests/test_repo_consistency.py`: 5 passed, run with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`. These cover README Status ↔ REGISTRY, the STATUS snapshot length (38 lines) and the `.env`-value scan.
- `git diff --check` for old head..head is clean.

## Findings

No blocking finding. F1, F2 and F3 are resolved at `6e9f194`.

Non-blocking notes (no re-review needed, whether or not they are applied):
1. **Optional editorial.** "omissions cross that margin" could read "four of the seven single-source omissions cross that margin". The Go caveat could add "subject to the capability clauses". The explicit list and the branch rule above it already prevent a misreading.
2. **Information for the owner-choice record.** Stopping now would be an owner choice made before the registered strengthening ladder. It is not research plan §8's Stage 2 stop, which requires Strengthen to still hold after the ladder. Such a record should state the last outcome with its bound and qualifier (A3), and not the §8 negative-result sentence. The current Next makes no such claim.
3. **Handoff upkeep.** When the root adopts this pass, these pending markers become stale and need editorial updates:
   - the README Status line;
   - Next's "Complete the targeted re-check of the result wording first";
   - REGISTRY "(wording re-check pending)";
   - STATUS In progress and the stale Next-step item 1.

## Limits

- No numerical rerun. Reproduction, admission and branch coverage are inherited from the prior review. The `.npz` arrays were listed but not re-hashed.
- The copied prior review was checked only by hash consistency (receipt, batch log, file), not against an original transcript.
- No full `make check` rerun. The writer's batch-log entry records a pass (604 tests). I ran only the consistency tests that bind the changed Status/REGISTRY lines.
- No Spark, S5 or literature checks; all are outside scope.
- Scratch: only `w1_prose_numbers.py` under `/private/tmp/exp017-recovery-20261008-DLw4rQ/wording-recheck/result-review/`. Its output contained only aggregates.

## Outcome

Changed-risk coverage:
- F1: the A3 bound and non-exclusion of .03–.05 changes, the detected negative Γ1 and its sign, the threshold crossings with n/CI/seeds, NC2, G4, the scoped Γ2 reading, the A3 Strengthen reason, the bounded-only Next, the two-sided-Go caveat and the non-release;
- F2: the artifact pointer;
- F3: the Status/REGISTRY/STATUS wording;
- immutability of the frozen header, Results, outputs, source, recipe and rules.

All pass. The prior result reproduction and admission remain covered by the 2026-10-08 result review.

**Disposition: pass for `6e9f19431557945f74f0fa83c5128f8d3dad1188`** (targeted result-wording repair).

**Full review: not due.** This is a wording repair of an unchanged pre-registered design and gate. Branch B is not a Stage 2→3 transition. There is no construct, endpoint or identification change and no cross-experiment contradiction. This gate has one material defect (F1), now resolved, so the two-defect audit trigger does not fire.

**Next task/gate:**
1. The root adopts this record, makes the adoption updates in note 3, and completes the batch checklist.
2. S5 remote cleanup remains a separately verified mechanical worker duty, outside this re-check.
3. The next scientific gate is the owner's choice: Strengthen as a new experiment with a recipe ADR and its own pre-registration review, or stop.

This pass alone does not complete the batch. No Strengthen, Stage 3, new experiment or cleanup is released by this record.

Final checkout state: clean at `6e9f19431557945f74f0fa83c5128f8d3dad1188`, tree `cfc576391a71a85a4a0c9f3476595c52324a3d41`. Only the scratch file under the launch path was written.
