# 2026-09-21: Review ADR-0010 adoption before EXP-013

**Who:** Codex, review-step
**Scope:** Review the sole commit after the previous review (`3652e5b`): `d3e3838`. Starting working tree was clean. Plan-session review; no experiment run.

## What was done
- Read STATUS, Stage 1 of the research plan, the registry, owner items, the adoption log and affected ADRs. Reviewed every changed file and the outcomes of the preceding two reviews.
- Checked that `accept + keep` agrees across ADR-0010, the research plan, the method and the EXP-013 adoption addendum. Parsed config values, the frozen header except Status, stored results and the SFT recipe are unchanged.
- Ran `make check` and independently compared the old and new rule-A implementations on synthetic summaries, including the exact alpha boundary. Recomputed model-free fold reports, matching counts, length AUROCs and digest using package functions and the registered seed; inspected only the stored model-free pre-flight among EXP-013 result files.
- Checked cache presence, sidecar revisions and v2 IDs without opening activation arrays; checked pinned input revisions and implemented loaders. Reproduced the offline T-2x2-clean cache mismatch. Scratch output is outside the repository.
- Added the [EXP-013 Reviewer note](../../experiments/EXP-013-s1-olmo3-7b-heldout-residual/README.md#reviewer-note-2026-09-21-after-pre-registration-not-decision-bearing), updated STATUS and the registry, and verified BH's error target against the primary-source Summary in [literature §3](../literature.md#3-measurement).

## Why
The prior review required executable adoption before EXP-013. The owner reports that both choices and the serialization fix are applied; this review checks the report independently while preserving blindness to EXP-013 scores.

## Outcome
- **Verdict: good.** The adoption matches the owner's decisions and fixes the previous handoff gap. Synthetic branches and model-free numbers reproduce; verification details and limitations are in the experiment's Reviewer note.
- The old code really fails to serialize its NumPy bool; the new code writes JSON with identical numerical decisions. No additional experiment-code change is needed.
- Scientific qualification: BH addresses the post − base tests and does not establish a global error guarantee for the full Go rule. LPO still only distinguishes Reframe from instrument failure. This is an interpretation limit, not a new threshold or owner option, and not a recurrence of the previous reviews' authorization or executable-adoption corrections.
- Adoption chronology properly names EXP-002 as already known. No EXP-013 residual/LPO score, activation array or new OLMo result was inspected. Baseline fitting, Dolci matching, published-fit extraction, Hub-enabled loader access and fit-cache ID alignment were not repeated. No next experiment was started.
- Validation: `make check` passes (ruff lint/format and 204 tests), repeated after the documentation edits. No raw/user text, heavy artifacts, tokens or private endpoints occur in the reviewed additions; tracked `data/` and `artifacts/` contain only documentation and a placeholder. No pre-existing working-tree changes need preserving.
- Next-session model advice was checked in the installed Codex catalog (fetched 2026-09-21, client 0.155.1): `gpt-5.6-sol` is listed and supports `high`. No global setting was changed.

## Open questions / follow-ups
- STATUS Next step 1 remains a separate EXP-013 run session, starting with the registered data/cache prerequisites. Stop before scoring if T-2x2-clean still fails; a code fix belongs in a separate session.
- No further ADR-0010 answer is needed. Existing DGX Spark and optional model-access owner items remain unrelated to this run.
