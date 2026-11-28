# 2026-11-29: EXP-050 independent result review

**Verdict:** PASS at `ad391f470263fa35549515dfb52e1c1b04490e6a`.
The registered disposition is `assess-whole-text` on all three checkpoints.
**Who:** Fresh OpenAI Codex `gpt-6.2-sol/high`, in a separate context
from the worker and pre-use reviewer. Both reviews share the same model,
effort and provider. The worker used OpenAI Codex with an unspecified
backend, so model-family independence from the worker is unverified.
**Scope:** Decisive result at
`8dfc4129b12a42ada476a6f4761439067a571eab..ad391f470263fa35549515dfb52e1c1b04490e6a`,
clean `main` at entry. The [pre-use review](2026-11-28-review-exp050-preuse.md)
covers the construct, registration, integration and synthetic admission.
This review starts from the [authorised batch](2026-11-28-batch-exp050.md),
[ADR-0085](../decisions/ADR-0085-direct-execution.md) and the frozen
[registration](../../experiments/EXP-050-s3-direct-execution/README.md).

## Reproduction

- Bound the PASS and profile digest at the launch commit
  `df2906532a82b2bc192d9446d6a59435a2650861` to the reviewed head. The
  guarded code and protocol match, and the final publication changes
  only the two permitted run fields in the registered header. The
  sole recorded final intent agrees with the config, model manifest,
  seed, action tokens, deadline, launch commit and final receipt. The
  exclusive phase directory contains the intent and three traces. The
  intent precedes the trace completion timestamps. Rechecked the 13
  pinned local files, four pinned package versions and three checkpoint
  identities, along with the profile and final trace digests.
- Regenerated the registered prompts and independently read each request,
  displayed key order, key assignment and requested answer from the text.
  All 48 parents had four matched layouts with two distinct targets per
  layout in each of the four cells. The menu and oracle answer matched
  across every presentation quartet. The pinned tokenizer reproduced
  the token counts and one-token extensions in P/Q order (393/1229).
  All saved indices and prompt digests matched the regenerated panel.
  Recomputed each of the 4,608 actions from the two finite saved logits
  with P on an exact tie. Executing the selected key against the parsed
  menu reproduced each executed row, answer and correctness flag.
- Recomputed the package summaries exactly and independently paired
  both commands by parent and rendered layout. Matched the same layout
  across cells before averaging each contrast within parent. Independent
  bisection of the Bernoulli KL bound at `.05/48` reproduced the 24
  order intervals and 12 paired intervals to within 2 × 10⁻¹². Every
  rounded table entry, tie count, deterministic policy mismatch count
  and checkpoint disposition agreed with the publication.
- The [final receipt](../../experiments/EXP-050-s3-direct-execution/results/final.json)
  has SHA-256 `686c6cb0122b79046975a9593e5b6c413f56f8643531f8715dd0b2af94a9e1a9`.
  Recomputed the 1,483 s deadline from the synthetic profile. Recorded
  wall time was 783.76 s. The final traces and intent occupy 1,590,187
  bytes, and the longest prompt has 75 tokens. All fall within the
  frozen limits. Verified 384 equal-length batches of four actions per
  checkpoint from the regenerated lengths and trace order.

## Outcome

On direct-execution-v1 (48 independent parents, generator seed 5002,
one unseeded base and one seed-0 fit per adapter), all minimal-text
cells are deficits across both orders. Each minimal-menu mapping
contrast clears the 20-point margin under the simultaneous 95% interval
family. Both adapters reliably execute named keys in both contexts.
The base clears the key threshold with Q first in both contexts, and
neither key cell qualifies across orders. The full-context mapping
cost clears the margin only for the two adapters. No context contrast
qualifies as a practical cost or benefit. Three context contrasts are
within the average margin and three remain unresolved. The 53/96
wild_bench full-text pairs with Q first and 1/96 with P first leave
that cell unresolved and do not resolve its paired context contrast.
The [decision tables](../../experiments/EXP-050-s3-direct-execution/README.md#results)
give all counts and bounds.

All three follow-up nominations meet the registered branch rule. The
comparative basis for testing a whole-text bypass is clearest for the
adapters, which clear the named-key reliability threshold across both
orders. EXP-046 supports feasibility of canonical whole-answer ranking
on its spent controls. Applying it to fresh labels and executing its
choices remain untested. The conclusions concern relative P/Q preference
and the executed answer on this shipping-label family. The instruction
and prefix contrasts each apply to the full corresponding prompt change.
The within-margin bounds concern layout-averaged effects. The replay
starts from saved logits and leaves independent forward-pass replication,
internal mechanism, free-route transfer and training attribution open.
No new inference or EXP-047 bank access occurred.

Full review: not due (the reviewed construct and design are unchanged).
No material finding requires repair. Scoped offline `make check` passed
Ruff and 26 tests. This closes EXP-050. Assessment of whole-text choice
requires a separate registration and pre-use gate.
