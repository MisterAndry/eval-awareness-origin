# 2026-09-27: ADR-0016 accepted; acceptance addendum and Consequences edits

**Who:** Claude Code (Opus 5.5, high)
**Scope:** ADR-0016 (R-E1, ADR-0015); ADR-0006 Known risk 6; ADR-0002 Status pointer; agent instructions; research plan; `methods/datasets.md`, `probes.md`, `stats.md`; glossary. No experiment touched, no score computed, no T-format item sent.

## What was done

- **Owner answer recorded.** The TODO item "ADR-0016 (complete)" was ticked with answer 1 (accept) as an uncommitted edit at session start. The item now records where the answer went.
- **ADR-0016** Status → accepted 2026-09-27. New sections:
  - "Acceptance": what acceptance authorises (R-E2 builds; rewriting only in a build session after the builders and tests exist) and what it does not (no item sent now; no validation run, Stage 2 run or Modal spending; no change to part 2's thresholds, margins, sizes or R-E4 branches).
  - "Acceptance addendum": the Stage 2 reading rules for reviewer notes N1–N3 and the R-E3 items for N4:
    - **A1 (N1):** the change beyond length is read from ΔW_lb (1 − α' interval, sign of ΔW); the length flag D_len = ΔW − ΔW_lb at 95%, with a caveat that W_lb is not length-invariant; the slope companion β (within-pair difference on log length ratio, in null-SD units); R-E2 tests for both.
    - **A2 (N2):** the random-direction clause of ADR-0002 (B) and §8 is a reported comparison, not a trigger. Go fires on "moves" plus MMLU; Strengthen on "bounded" or "inconclusive". The three reasons are recorded. A future rule needs an amendment with a stated error rate and a pre-flight on R-E4's NC2 data.
    - **A3 (N3):** a "bounded" Conclusion states |ΔW| < 0.05 and that 0.03–0.05 is not excluded. New qualifier "bounded below δ_move" (reported, not an outcome). §8's Stage 2 stop gets the same wording.
    - **A4 (N4 and N1's follow-up):** R-E3 estimates the chance of a spurious design failure from the 16 conditions jointly if D is scored, and recomputes N1's length share on D's actual ratios. No threshold is set.
  - "Adoption edits". In-place pointers in P2.3 mark the replaced length rule and the rows that A2/A3 read.
- **Consequences edits:**
  - The rewrite exception and its pointer in AGENTS.md §5 now name T-format items. Scope limits: an R-E2 build session only, after builders and tests; new sources only after the licence check covers sending text to Anthropic. T-2x2, SAD and Needham stay excluded.
  - ADR-0006 Known risk 6 got a dated addendum (pinned prompt, filters and judge; same served judge id or re-judge everything), plus a Status pointer.
  - ADR-0002's Status line points to P2.3 and the addendum.
  - Research plan: the Stage 1 decision notice (ADR-0016 is the §1.5(B) Reframe ADR), §0 primary measurement, §4 (route, §2.2 seeds, §2.3 endpoint, §2.4 rule-mapping table on W and calibration), §5 (dependent variable, §3.2 seeds, §3.4 thresholds not mapped), §8 Stage 2 stop.
  - `datasets.md`: a T-format row in the test-set table, §2.6 (build contract: pairs, D, C, precision gate, null subset, identity, exclusions), the rewriter scope in §5.1, and §5.3 (how T-format differs from §5.1).
  - `probes.md` §10: readouts, estimators including β and D_len, control readouts, pre-use checks, companions.
  - `stats.md`: a W section (bootstrap, Stage 2 interval, multiplicity, margins, outcomes and qualifiers, reading rules) and seed power.
  - Glossary: "T-format", "Paired format win rate (W)", "Length-balanced W (W_lb)"; the AUROC entry.

## Why

STATUS Next step 1 after the owner's answer 1: write the N1–N3 addendum as reading rules, record N4 for R-E3, then make the Consequences edits.

## Outcome

- ADR-0016 is accepted. The design is fixed; W is not validated, and T-format is not built.
- **Deviation 1 (declared).** AGENTS.md §5 was edited, although Consequences specified an edit to the client-specific instructions. Its sentence fixed the rewriting exception to T-heldout by name, so leaving it would contradict the accepted exception.
- **Deviation 2 (declared).** A1 adds two reported quantities, D_len and β, and asks R-E3 to report β in R-E4. Neither is decision-bearing. A3 adds the qualifier "bounded below δ_move". No threshold, margin, size, outcome class or branch changed.
- The flag level (95%) and the attribution level (1 − α') are reading choices made in this session, after the reviewer's N1 model; the addendum says so.
- `make check` passes.

## Open questions / follow-ups

- **Next session (R-E2, build):** the T-format builders, model-free, with tests. No rewriting before them.
- **R-E2 build plan:** new C sources and licence checks (R6); the chunk directory for T-format; the judge's served id must equal v2's.
- **R-E3:** the A4 items; β for L0/L2 among R-E4's reported quantities.
- **Owner:** back up the rewrite outputs after each rewriting build (a TODO item is added by that build).
