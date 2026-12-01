# 2026-09-27: Review of the ADR-0016 acceptance (addendum A1–A4 and Consequences edits)

**Who:** Claude Code (Opus 5.5, high), step reviewer, fresh session started by the owner. **Not independent:** Opus 5.5 wrote the reviewed addendum.
**Scope:** commit `cf504b8`. It covers ADR-0016's Status, "Acceptance", the acceptance addendum A1–A4 and "Adoption edits"; ADR-0006 Known risk 6 addendum; the ADR-0002 Status pointer; agent instructions; the research plan; `methods/datasets.md`, `probes.md`, `stats.md`; the glossary; TODO, STATUS and the session log.

## What was done

- **Protocol.** This was an acceptance session for a Stage-level ADR (ADR-0015 R-E1), after the owner's answer 1.
  - The TODO item is ticked, and its answer says where it was recorded.
  - A1–A4 follow the suggested resolutions of the R-E1b review's N1–N4. A1 reads the change beyond length from ΔW_lb, adds the flag ΔW − ΔW_lb and the slope companion. A2 replaces the random-direction clause by a reported comparison and gives reasons. A3 states the bound of "bounded". A4 adds R-E3 items.
  - No threshold, margin, size, outcome class or R-E4 branch changed. I compared P2.2–P2.3 before and after: the only edits there are the pointers to the addendum.
  - A2 removes a trigger disjunct from ADR-0002 (B) on the W scale. The proposed P2.3 table already labelled that comparison "reported", the change was written before any T-format score, and ADR-0002's Status line points to it.
  - Both deviations are declared. The AGENTS.md §5 edit was needed, because its sentence tied the exception to T-heldout by name. The reading-level choices (95% flag, 1 − α' attribution) are labelled as made after the reviewer's N1 model.
- **Hygiene.** `make check` passes (276 tests) and the tree was clean. Only `artifacts/README.md`, `data/README.md` and `data/samples/.gitkeep` are tracked under data/artifacts. The diff has no user text, no benchmark item, no endpoint and no token.
- **Consistency of the Consequences edits.**
  - The rewrite exception in the agent instructions, AGENTS.md §5, ADR-0006 Known risk 6's addendum, `datasets.md` §5.1/§5.3 and the ADR's "Acceptance" agree on the rewriting scope: Haiku 4.5 sub-agents, T-format items only in an R-E2 build session after builders and tests, new sources only after the licence check. They agree on the pinned prompts and judge, and on the exclusion of T-2x2, SAD and Needham items.
  - The research plan (§0, §4 §§2.2–2.4, §5 §§3.2/3.4, §8), `probes.md` §10, `stats.md` and the glossary match ADR-0016's definitions.
  - `stats.md` restates the margins and outcome classes. It says that ADR-0016 wins where they differ, so I left it as a methods summary.
- **Recomputed** (scratchpad, package data loaders; model expectations, no sampling):
  - The addendum's quotations of N1 hold: ΔW_lb/ΔW for a pure loading change is 0.17–0.18 here, against 0.21–0.24 in the R-E1b review ("about a fifth").
  - A1's unit-test claims hold. β = k ÷ SD_null follows from OLS on an exact line. D_len = 0 under the stated conditions holds only if every half has at least 20 pairs (N6).
  - **New (N5):** the flag D_len also responds to a pure change of format shift δ when the readout already has a length loading β. At β ∈ {−2, −1, +2}, δ + 0.3 gives ΔW +0.071 to +0.111, ΔW_lb +0.099 to +0.116, and D_len −0.006 to −0.028, with the sign opposite to ΔW. At β = 0 it gives 0.000. A pure loading change gives D_len with the sign of ΔW (+0.160, −0.142).
  - Inputs: the 985 kept one-direction rewrites of the T-heldout v1 manifest, with lengths of the rewrite and of the raw-pool original. W_lb's halves are pooled within each label, because several v1 sources have fewer than 20 pairs with b shorter. These are approximate ratios, not D's.
- **Not checked:** D_len's SE, so I cannot say whether its interval would exclude 0 at C's sizes. I did not re-read the part 1 and part 2 numbers that the R-E1b review already reproduced.
- **Edits.**
  - ADR-0016: reviewer notes N5 (D_len is not specific to length loading; A1.1 has no sufficient condition when the flag fires; a suggested resolution before the Stage 2 pre-registration) and N6 (the fixture for the D_len test).
  - STATUS: pointers to N5 and N6 in Next step 1.

## Why

The owner asked for a step review of the acceptance session (`/review-step`) before R-E2 starts.

## Outcome

**Verdict: good.**
- The acceptance follows the owner's option 1 and the review's suggested resolutions. The Consequences edits are complete and consistent across agent instructions, ADR-0006, the research plan and the methods files. Nothing was sent, scored or spent.
- It is not excellent because of A1's length flag (N5). As written, the flag's caveat would call a pure format change a length contribution whenever the readout carries a length loading. When the flag does reflect a loading change, A1 still does not say whether "beyond length" may be claimed. This is a Stage 2 reading rule. It does not affect R-E2, R-E3's design or R-E4's branches, and it can be fixed by an amendment before the Stage 2 pre-registration.

Full review: not due (4/12 step reviews since `7327a0c`, counting this one; the next session is an R-E2 build, not a gate; next gate: R-G's design ADR, the first Stage 2 pre-registration or the first run that spends Modal budget).

## Open questions / follow-ups

- **R-E2 builders session:** STATUS Next step 1. It is model-free, with tests, and sends nothing.
- **R-E2 estimator session:** N6's fixture for the D_len test.
- **R-E3 or the Stage 2 pre-registration:** N5, which covers A1.2's sign condition, a sufficient condition for "beyond length" when the flag fires, and the converse case in A4.2. The change needs an ADR-0016 amendment accepted by the owner before the Stage 2 pre-registration uses A1.
