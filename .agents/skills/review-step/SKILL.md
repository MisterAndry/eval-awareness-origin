---
name: review-step
description: Independently verify an explicitly assigned repository gate in a fresh session. Return an English technical verdict for the exact reviewed range.
---

# Review an assigned gate

Use this procedure only when the coordinator delegates an authorised review or the owner explicitly assigns you the review in a fresh standalone session. The caller is the coordinator or, in a standalone review, the owner. If you have worker context or personal memory about the work, ask the caller for a fresh session.

## Establish scope

Follow the read order in `AGENTS.md` §2. Resolve the gate, base and head, previous coverage, permitted evidence, resource limits and write scope from the assignment and repository. Default to read-only. Record the initial working-tree state and full hashes. Review the committed range using independent evidence. If a missing or contradictory instruction affects the verdict or access to evidence, return that issue to the caller.

## Verify the evidence

Inspect the relevant diff and original evidence for this gate. Combine related checks under the review triggers in `AGENTS.md` §5.

When using a shared Python environment, verify before running checks that the imported project modules resolve inside the checkout under review. Check their resolved file paths using the same interpreter and environment as the checks.

- **Design or pre-registration.** Trace the question through the comparison, metric and registered decision. Check known evidence, prerequisites, confounds, resource estimates and branch reachability. Test whether a simple nuisance strategy could trigger the conclusion. Respect the score boundary.
- **Decisive result or final validation.** Start from the saved inputs or traces permitted by the registration. Verify digests and versions, reproduce decision quantities with the registered seeds and package functions, and independently check consequential steps against the recorded actions or another calculation. For re-analysis, match the earlier summary first. Report the unit of inference, sample size, seeds, uncertainty and branch. If evidence is missing, state which finding remains unverified. A review does not authorise a replacement run.
- **Numerical integration or engineering.** Follow the actual caller through the changed path. Exercise a boundary case, a known answer or a counterexample that would expose a plausible error. Check hashes, relevant tests and the runnable handoff.
- **Scientific claims.** Apply the inference rules in `AGENTS.md` §6. Check what the comparison held fixed and whether the design identifies the claimed cause. For a subset claim, inspect the effect without that subset. For a failed margin, identify what the interval still permits. Where relevant, check raw versus chat rendering, refitted versus fixed readout, source versus curation, and the common-original requirement for Gamma2. Verify new literature claims under §8.

Keep work within the assigned permissions and resource envelope. Preserve frozen results, rules and inputs. Use local scratch space for independent calculations and follow the repository's data-handling rules.

## Verdict and handoff

Return PASS, FIX-BEFORE-USE or OWNER-DECISION for the exact gate and head. Rank material findings by consequence. For a fix, identify the affected claim or release, its evidence, who can repair it and what must be checked again. Reserve owner decisions for choices outside the approved scope. Send scientific and code repairs back to the worker via the caller.

Prepare an English review record for `docs/log/` per §5. Include coverage, the fresh-context boundary, independent checks, reproducibility limits and the next gate. Report the actual worker and reviewer models, families and providers, shared identities, and any unknowns. Record full-review disposition as “completed (scope)”, “due (new trigger)” or “not due (reason)”. With an explicit write assignment, save the review record and update the batch log and any changed STATUS or REGISTRY entry, run the relevant `make check`, commit and report the working-tree state. For a read-only assignment, return the record and evidence pointers to the caller for filing.

Follow the language rules in `AGENTS.md` §3. Lead with the verdict, evidence, limits, required action and responsible party. Point to the review record and commit or, for a read-only handoff, the reviewed head.

## Public release review

For an assigned release, identify both source and exported heads. Follow the
[update guide](../../../docs/methods/NEXT-RELEASE.md) and
[release procedure](../../../docs/methods/public-release.md). Independently
compare parents, timestamps, identities and approved metadata substitutions.
Audit all reachable revisions, including deleted files, messages, archives
and binary metadata. Check data rights, frozen measurements and the mapping
from cited original commits. Verify a clean offline checkout without private
credentials after dependency installation. Trace the report and figure to
the registered evidence, uncertainty and limits. Verify citation, license
boundaries and reproducibility instructions. Document blind spots and block
unresolved disclosures. Never include sensitive matches in the review.
A passing review does not grant upload or deletion authority.

Check Spark and other compute records for actual destinations, SSH aliases,
credentials, internal paths and URLs embedded in shell commands. Distinguish
variable names and synthetic examples from live values. Require evidence of
a trusted local comparison and list unavailable historical inputs. Keep
private configuration out of reviewer clones. Record the verdict outside
the sealed candidate. Corrections require a new export and review.
