---
name: review-step
description: Independently verify a repository gate when a coordinator explicitly assigns it to a fresh OpenAI reviewer. Return an English technical verdict to the calling agent.
---

# Review an assigned gate

You are the reviewer. Use this procedure inside the delegated review. When the owner asks for a review in ordinary chat, the coordinator handles the request and assigns the authorised gate to a fresh reviewer. The owner can use natural language.

## Establish scope

Start with `docs/STATUS.md`, its linked batch log and the read order in `AGENTS.md` §2. Resolve the gate, base and head revisions, previous coverage, permitted evidence and write scope from the assignment and repository. Record the initial working-tree state and full hashes. If a missing or contradictory instruction affects the verdict or access to evidence, return that specific issue to the caller. The worker's account is a claim to verify. Review independently from scoped repository evidence in a fresh context, without worker history or personal memory.

## Verify the evidence

Inspect the relevant diff and original evidence for this gate. Combine related checks under the review triggers in `AGENTS.md` §5.

When using a shared Python environment, verify before running checks that the imported project modules resolve inside the checkout under review. Check their resolved file paths using the same interpreter and environment as the checks.

- **Design or pre-registration.** Trace the question through the comparison, metric and registered decision. Check known evidence, prerequisites, confounds, resource estimates and branch reachability. Test whether a simple nuisance strategy could trigger the conclusion. Respect the score boundary.
- **Decisive result or final validation.** Start from the saved inputs or traces permitted by the registration. Verify digests and versions, reproduce decision quantities with the registered seeds and package functions, and independently check consequential steps against the recorded actions or another calculation. For re-analysis, match the earlier summary first. Report the unit of inference, sample size, seeds, uncertainty and branch. If evidence is missing, state which finding remains unverified. A review does not authorise a replacement run.
- **Numerical integration or engineering.** Follow the actual caller through the changed path. Exercise a boundary case, a known answer or a counterexample that would expose a plausible error. Check hashes, relevant tests and the runnable handoff.
- **Scientific claims.** Apply the inference rules in `AGENTS.md` §6. Check what the comparison held fixed and whether the design identifies the claimed cause. For a subset claim, inspect the effect without that subset. For a failed margin, identify what the interval still permits. Where relevant, check raw versus chat rendering, refitted versus fixed readout, source versus curation, and the common-original requirement for Gamma2. Verify new literature claims under §8.

Keep work within the assigned permissions and resource envelope. Preserve frozen results, rules and inputs. Use local scratch space for independent calculations and follow the repository's data-handling rules.

## Verdict and handoff

Return PASS, FIX-BEFORE-USE or OWNER-DECISION for the exact gate and head. Rank material findings by consequence. For a fix, identify the affected claim or release, its evidence, who can repair it and what must be checked again. Reserve owner decisions for choices outside the approved scope. Send scientific and code repairs back to the worker.

Prepare an English review record for `docs/log/` per §5, including coverage, independent checks, reproducibility limits, worker and reviewer model identities where known, shared family/provider, and next gate. Record full-review disposition as “completed (scope)”, “due (new trigger)” or “not due (reason)”. With an explicit checkout write assignment, save the review record and update the batch log and any changed STATUS or REGISTRY entry, run the relevant `make check`, commit and report the working-tree state. For a read-only assignment, return the review record and evidence pointers to the caller for filing.

Write everything in English. Address progress updates, questions and the final handoff to the calling agent. Lead with the gate verdict and identify the evidence, uncertainty, limits, required action and responsible party. Point to the review record and commit (or reviewed head for a read-only handoff). The caller decides what warrants an owner update and interprets the findings for the owner.

## Role defaults

The coordinator selects the reviewer and reasoning level before launch under the current task matrix in `docs/decisions/ADR-0027-openai-only-agent-workflow.md`. The reviewer records the actual assignment and uses the scientific model and protocol pins in the registration.
