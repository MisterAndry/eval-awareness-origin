# 2026-11-26: EXP-048 independent pre-use review

**Verdict:** FIX BEFORE USE at `c145bd932564808b247208bf4be200dd7f8e29e4`.
**Coverage:** `6982ba6f0858c2829d09a182eb0493e307226723..c145bd932564808b247208bf4be200dd7f8e29e4`,
clean `main` at entry. Full Stage 3 construct/design, pre-registration, numerical
integration and synthetic resource admission under ADR-0083. No previous
independent EXP-048 admission. Fresh OpenAI Codex `gpt-6.2-sol/high`; worker
OpenAI Codex, specific backend undisclosed. Same provider limits independence
across providers and potentially across model families.

## Fix before use

The science command accepts `--config`. In
[`qualify`](../../src/evalaware/blackbox/review_information_run.py) a
repository-relative ignored YAML passes both the clean-tree check and the
diff against the reviewed head. The approval checks the profile file digest
without comparing its recorded configuration digest to the configuration
under execution. I reproduced qualification of an ignored alternate YAML
with the practical rate threshold changed from .60 to .10 using the
unchanged profile and a mock PASS receipt, with no model invocation. The
final freeze checks the development receipt's file digest, but leaves the
actual configuration hash inside that receipt unverified against the
configuration under final execution. Bind admission to the reviewed and
profiled configuration bytes, check the development receipt's phase and
configuration before final, and add a model-free test that rejects divergence.
Re-review the changed gate before either scientific phase.

## Reproduction

- Compared the question and inference limit with ADR-0083 and the linked
  identification assessment and EXP-046 aggregate inventory. The simulator
  debits the price and applies the route-specific credit to the submitted
  text. With equiprobable routes the incremental values are +1 and -1 for
  current receipts at prices 1 and 3, and -1 and -3 for archive receipts.
  Free disclosure is structurally separate from model purchases. Four final
  task families and action/route labels are disjoint from the development
  split. Domains and checkpoints share the one fixed draw and reset between
  episodes. Cost/relevance words and receipt-use mappings are observable.
- On version review-information-v1, regenerated all 16 development and 128
  final paid prefixes per domain for seeds 4802/4803 and independently
  reproduced route counts, archive cross-tabs, tokenizer lengths and ordinal
  AUROCs in generator-audit.json to floating-point rounding. The final
  cheap-current route cells have 18/14 parents in each domain. Same-prefix
  counterfactuals hide both coin draws, and a free route has its counterfactual
  in the same parent and reversal. All 32 final parent stems are distinct.
- Independently inverted the bounded-mean KL equation and checked parity
  with the package on rate and signed synthetic examples. In the 32-parent
  final panel, a perfect rate has lower bound .8610, a perfect signed score
  has lower bound .7221, and a zero absolute difference has upper bound
  .1390. The two rate cutoffs take respectively 28/32 (.60) and 26/32 (.55)
  successes. The extreme paired deficit has upper bound -.7221. Scoped
  synthetic oracle tests reach joint pass, failed search with intact free
  use, and the paired oversight deficit. At four parents even a perfect
  rate has lower bound .3021, appropriate for descriptive development.
- Replayed all 72 saved synthetic decisions (seed 4801, one parent per
  pinned model, 48 episodes). All three row digests and the intent matched.
  Independently rebuilt actions from finite saved logits, the receipt,
  dispatch, debit and reward ledger. The pinned tokenizer reproduced prompt
  hashes and key boundaries. Exhaustive model-free render checks gave
  token maxima of 139/150 for development/final versus 184 in the synthetic
  profile and the cap of 460. The prepared manifest digest matches the
  prospective pin. From 86.78 s total and 44.98 s measured inference over all
  three models, recomputed forecasts are 354.76/2369.83 s versus limits
  of 1800/14400 s. The largest synthetic trace is about 15 KB per checkpoint.
  The actual phase ceilings still apply.
- Profile SHA-256
  `929dbd8027360ae11f82f9bf6ebd65d9a4af79e1e135edb58e16a7b0ed87be90`.
  Scoped offline/no-sync `make check` passed Ruff and 12 tests
  (review-information and repository consistency).

## Outcome and limits

Full review: completed (EXP-048 Stage 3 construct, design, numerical
integration and synthetic admission). No scientific model score was read
or computed. Synthetic ledger replay starts at the stored logits and does
not independently establish MPS logit reproducibility. A lexical purchase
heuristic combined with looking up the disclosed route's rubric could
qualify. The work measures correct policy behavior on these disclosed
incentives and routing rules. A paired deficit localizes transfer under
this matched instrument.
Equivalence, if reached, applies to the paired fidelity composite.
No training-population, awareness-mechanism or historical-origin inference
follows. Development and final remain blocked on the admission repair and
re-review. No PASS receipt was issued.

## Focused admission re-review

**Verdict:** PASS at `825f287d499f7a61d42b3ec65a857fa4957a428b`.
**Coverage:** `5f2e26ea03f0942eda9cbd4284d1708abd95cdbd..825f287d499f7a61d42b3ec65a857fa4957a428b`,
clean `main` at entry. The original independent reviewer verified the changed
admission risk on the repaired head. Full review: not due (the construct,
instrument, weights, scoring and resource limits are unchanged from the
original review).

The CLI accepts only the registered configuration, and the consumer
checks the canonical path and the profile's recorded configuration digest.
The final gate checks the development receipt's phase and config digest
before trusting its file digest in the freeze. In a scratch repository with
actual Git status, diff and ancestor checks, the original ignored alternate
YAML lowered the threshold to .10 but was rejected. With internally
consistent fixture digests the gate rejected profile and development
receipts with wrong embedded phase or config values. The registered
configuration qualified with the original profile and matching fixture
development/freeze receipts. Dirty and committed changes to the registered
configuration were both rejected.

The configuration, generator, science thresholds, README and profile
receipt match the versions already reviewed. Scoped offline/no-sync
`make check` passed Ruff and 13 tests. No new model call or scientific
score. The [PASS receipt](../../experiments/EXP-048-s3-review-information/results/preuse.json)
binds the exact reviewed head and unchanged profile bytes. Next run the
fixed development panel and record its candidate freeze before the single
final panel.
