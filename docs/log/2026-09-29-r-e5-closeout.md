# 2026-09-29: Apply ADR-0017 option 1 and close R-E5

**Who:** Codex (GPT-6).
**Scope:** Plan session, STATUS Next step 1; ADR-0017 owner disposition and ADR-0015 R-E5. Starting commit `d57c99d6c9a86e3920dfa4cb495e8fbfa62587e7`; the only pre-existing edit was the owner's `1` in the ADR-0017 TODO item.

## What was done

- Recorded the existing owner answer as option 1 in [ADR-0017](../decisions/ADR-0017-re5-endpoint-scope-and-attribution.md) and completed its TODO item. The owner explicitly requested application and the next plan step, so the unchecked box did not require asking for the same decision again.
- Completed R-E5 in a separate section of that ADR: exact endpoint version bound to EXP-014's frozen code/input inventory, scope, Stage 2/3 mapping, calibration eligibility and remaining implementation prerequisites. Preserved the scientific margins, source mixture, raw template/readout and sign policy.
- Applied F1–F3 of the [full pre-R-E5 review](2026-09-29-review-research-re5-gate.md): descriptive length/source sensitivities, symmetric primary Γ2, raw-only validation scope. ADR-0016 retains its old A1/N5 text as explicitly superseded history. Updated the research plan, methods and glossary.
- Scheduled F4's shared-original ancillary bootstrap specification/build before new d_null/β inference. Added F6's final-rendering audit to future independent dataset requirements; current C stays frozen with the documented footprint.
- Used F5's measured official-reference item uncertainty for the full pre-specified seed-SD planning range and a larger item-error sensitivity. Added the numerical table only in the dated post-run [EXP-014 R-E5 planning note](../../experiments/EXP-014-s2-tformat-validation/README.md#r-e5-planning-note-2026-09-29-descriptive-not-decision-bearing); updated its REGISTRY pointer. No experiment ID or run was created.
- Removed causal terminology from the unused `stats.paired_format.length_reading` return keys/docstring and added a two-sign test of the descriptive contract. Its Boolean conditions and all estimators are unchanged; no repository caller or saved result uses those keys. Historical run reproduction remains tied to its original code revision.
- Updated STATUS: R-F accounting is the next single task. The R-E5 readiness table carries the remaining gates, including capability protocol gaps, Fieller/pilot integration, future factorial inference and data pins/exclusions.

## Why

The requested next step followed the owner choice and the complete research review. Under [ADR-0015](../decisions/ADR-0015-re-measurement-validation-stages.md), validation alone was not endpoint adoption. The close-out needed an exact version, a defensible interpretation, calibration/power disposition and a clear hand-off without beginning training or redesigning from C.

The `eval-awareness-context` skill was consulted for workflow; current repository records and the complete review supplied the scientific evidence. No sub-agents were launched.

## Verification and outcome

**Verdict: R-E5 complete for the scoped raw W procedure; Stage 2 still not ready for pre-registration or training.** No new owner endpoint decision is pending. Calibration denominator eligibility is the existing P2.4 decision on the registered mixture, conditional on the source/reference limitations in EXP-014. There is no LoRA numerator or measured training-seed variance.

Planning input reproduction checked the saved bootstrap-array digest against the original summary, then reproduced its official W contrast interval using the package's interval function. The summary supplied the point. No rendering-level checkpoint score arrays were loaded or analysed (inventory files were hashed only), no new scorer was fit/applied, and no D checkpoint score was produced. Conditional Monte Carlo used the pipeline seed and the P2.5 model; interval/outcome calculations were checked against `stage2_decision`. All numerical results, assumptions, counts and Monte Carlo uncertainty are in the experiment note. Scratch scripts/output are in `/tmp/evalaware-re5-closeout-3JDa3d`; the note gives the reproduction recipe without requiring those temporary files.

`make check` passed: Ruff clean, 118 files formatted, 348 tests passed. The frozen experiment header, Results, Conclusion and Next remain byte-identical; no result JSON, config, recipe or manifest was edited. All 102 other frozen inventory hashes match, including the manifests/configs; only the documented reading helper changes an inventory code file. Local documentation links, English-only edits and `git diff --check` were checked; STATUS is 42 lines against its 45-line limit.

## Open questions / follow-ups

- Next: R-F's rendered token/mask/packing/step accounting build under ADR-0012 R7(b), with an owner ADR/TODO only if the equal-token/equal-step constraints conflict.
- R-G must supply the symmetric training intervention, response/rewriter policy and manipulation check before Stage 2 pre-registration. The pilot's exact arms/seeds and measured compute budget remain to be fixed there and in its pre-registration.
- Complete the ancillary dependence repair before new inferential d_null/β use; preserve historical outputs and independently version any re-analysis. Future test builds audit final renderings before scoring.
- The existing owner archive-backup/checksum action remains open. No new download, rewrite/judge call, inference, training or paid compute was performed.
- No deviation from the requested scope. R-E5 closure does not reopen the Stage 1 decision, promote H-dose, validate chat, or start the next task.
