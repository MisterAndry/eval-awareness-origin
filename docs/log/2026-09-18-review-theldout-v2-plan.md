# 2026-09-18: review of the T-heldout v2 plan session

**Who:** Claude Fable 5.1 (reviewer between cold sessions), with the owner
**Scope:** Stage 1, ADR-0007 (accepted), T-heldout v2 plan (`datasets.md` §2.2), EXP-011 draft; documentation only

## What was done
- Read commit `d76d05d`: ADR-0007 Decision and Consequences, `datasets.md` §2.2, the EXP-011 draft, STATUS, TODO-for-human.
- `datasets.md` §2.2, build step 1: added a proposed label-blind pool rule, exact `text_hash` exclusion of `allenai/Dolci-Instruct-SFT` prompts from both labels' pools, for the owner to accept or reject with the plan.
- TODO-for-human: the approval item now names the two sub-decisions (IFEval in or out; the Dolci exclusion) with the reviewer's recommendation for each.

## Why
The plan awaits the owner's approval; the review adds the one rule that is cheap during a build and expensive afterwards.

## Outcome
- Verdict on the plan session: good. Licences and constructions were checked on primary pages, the pinned files were compared with the originals, the size accounting has a pessimistic case above the 1 000 floor, rejected candidates are listed with reasons, the reserve rule is fixed before the build, and the SFT-sibling exposure of OLMo 3 (WildChat and OASST-derived prompts in Dolci-Instruct-SFT) is a real finding that EXP-002 would otherwise have met unprepared.
- The agent's correction of the reviewer note is right: under the symmetric-direction rule D_para compares the free half with the full set and isolates nothing; report-only is the correct status.
- Accepted as written: five eval sources with mixed genres, the per-source trigger (lower CI bound of the best surface baseline > 0.70 or semantic ≥ 0.85), the marginal-pass label, the shared rewrite cache, the pilot before the full run, `heldout-rewrite-v3` only by owner decision.
- Risks the build session should expect: the `paraphrase_free` prompt was written for chat requests and short questions, and IFEval and InFoBench items carry explicit constraints and inputs that a paraphrase can drop; the pilot decides whether the prompt holds. The Pro plan hit its limits twice during the v1 build; 60–85 chunks will likely hit them again.

## Open questions / follow-ups
- Owner: tick the plan in TODO-for-human with the two sub-decisions.
- Build session: apply the Dolci exclusion only if the owner accepted it; report removed counts per source.
