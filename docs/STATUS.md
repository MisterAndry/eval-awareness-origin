# STATUS: read this first

_Last updated: 2026-11-08 (unscored build ready for integration review)._

**Active batch:** B-2026-11-08-context-judgment-build, UNSCORED BUILD ONLY.
[Authorization / batch log](log/2026-11-08-batch-context-judgment-build.md).
Initial clean main/HEAD 59cfbbdc9524dd36f6169a37527e4968d163c825 verified.

## Current gate

- Owner adopted [ADR-0051](decisions/ADR-0051-evidence-grounded-context-judgments.md).
- [EXP-047](../experiments/EXP-047-s3-context-judgment-design/README.md) stays
  planned/unreleased for scoring. Concrete development-only build/audit is pinned.
- Strict config, renderer/independent parser, S/separate S_end/EOS consumer,
  parent216-slot summaries/uncertainty/decisions and locked scientific run built.
- Scoped make check:24 safe new/config/repository tests pass; no broad collection.
- [Design review/F1 closure](log/2026-11-08-review-context-judgment-design.md)
  remains complete. New combined implementation review pending exact build commit.
- EXP-046 S/S_end/actual execution and quoted-six tokenization limits preserved.

## Resources and stops

- <=3600 local CPU seconds/100MB combined NEW build/development/scratch.
- Worker conservative <300CPU seconds/<55MB; review reserved <=600CPU/15MB.
- Zero trained-model loads/calls/scores, downloads or external/remote/paid compute.
- No final-bank generation/access, historical sealed-bank work, SFT or EXP-038.
- One candidate; zero model-guided wording iterations; token contracts admitted.
- Historical invocation deviation/nonexposure limitation remains recorded.
- Final SPEC/domains/custody interface only; actual humans/wording/seal pending.

## Next

ONE fresh gpt-6.1-sol/high Standard $review-step build/numerical/actual-consumer
review at committed head, worker writes paused; same reviewer for changed risks.
PASS releases no calls. Later measured resource admission, independent final
human authorship/custody/two-reader audit/seal before development, explicit finite
development release, freeze, one-shot independent final and result gates remain.
