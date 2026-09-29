# 2026-09-29: review-sft-source-build

**Who:** Claude Code (Opus 5.5, high), `/review-step`
**Scope:** step review of `98bb809` (SFT-source build, ADR-0020 order step 2; build session). Boundary: everything after `0bc0e3d`, the owner-answer commit that followed the last step review `c204035`.

## What was done
- Read STATUS, ADR-0020 D1–D8 and its order of sessions, the session log, the `datasets.md` §4.1 diff, the dataset and exclusion configs, `sft_sources`, the loader and `rg_preflight` diffs, and the outcomes of the two previous step reviews.
- Recomputed from the stored pools and reports, with the package functions and seed 0 (scratchpad only):
  - `load()` of all three pools passes both digest checks; `pool_sha256` and `exact_items_sha256` equal the pins; n = 221 710 / 155 780 / 100 000.
  - Funnels, per-list overlap counts, excluded counts and `references_sha256` (`c2d23020…`, 48 168 hashes, 0 hash-only entries) match `datasets.md` §4.1; the pools are in sample-key order with no duplicate id or content.
  - Independent residual check: `exclusion_references` rebuilt and matched against every user turn of the three final pools (raw and normalised, exact and near): 0 hits in all 7 lists.
  - `scripts/report_sft_native_positions.py` rerun: byte-identical JSON (`951675ec…`), every number in the §4.1 table.
  - Dolci No-Tools: 1 545 024 distinct ids in 1 924 533 rows. First 5 000 pool conversations: 97.4% fit 2 048 tokens (base tokenizer, bare ChatML), 339 assistant tokens on average, about 17.7 k conversations per 6 M loss tokens.
  - Composition of the pool head against the whole pool (finding 1).
- `make check` before the edits: 408 passed. The diff has no dataset text, SAD item, endpoint or token; test strings are synthetic; tracked `data/` and `artifacts/` hold only the permitted READMEs and the samples placeholder.
- Edits: reviewer note in `datasets.md` §4.1; STATUS Next 1 split into (a) settings, SFT rewrite path and pilot plan, (b) the pilot run, with the pilot sample drawn over the planned bulk range; STATUS Known gaps' T-heidari wording corrected.

## Why
Step review between sessions (ADR-0009). The pools are the inputs of every Stage 2/3 arm; an error in unit rules, exclusions or order would enter every later number silently.

## Outcome
**Verdict: good.** The build follows D2/D6/D8 and ADR-0019 R3. Every output has a version digest and a digest-checking loader, and the deviations are label-blind and written down with reasons. Every number the report carries reproduced exactly. The Dolci id finding was handled correctly (discarded before pinning). Findings:

1. **The pool head is not a uniform sample of the pool (new; STATUS Next changed).** The prefix cap keeps the earliest members of each family in sampling order, so members of capped families concentrate at the front. In WildChat they are .262 of the first 2 000 originals, .172 of the first 43 000 and .079 of the whole pool; multi-turn share and median prompt tokens drift with position too (numbers in the note). The session's plan to pilot "on the first WildChat pool originals in sampling order" would therefore measure yield on a sample about 1.5–2× richer in templated families than the bulk. It would also report whole-pool statistics that do not describe what is sent. The note asks the pilot to draw its sample over the planned bulk range, fixed before any output. It asks the builds to report statistics of the originals actually sent and selected. Not a build error: D2 fixed the v2 rule, and T-heldout/T-format share the property.
2. **Response whitespace (minor).** First-exchange responses are stored stripped, while D3 says "unchanged". The change is label-blind and identical across format arms; the count of affected responses was not measured.
3. **T-heidari wording (corrected).** STATUS said T-heidari's exposure to the full Dolci corpus was unchecked. Its exact Dolci exposure is flagged per item at build (§2.4); only near overlap is unchecked.
4. **Next step size.** Pinning settings, writing the SFT rewrite path with the response-congruence criterion, fixing the validation n and stop rule, and running the pilot is more than one session, and the stop rule must be committed before any output is read. STATUS Next 1 is now two sessions.

Not checked: a second UltraChat build (the byte-identity claim; the pool digest and exact fingerprint do match the pin); the pre-flight budget reproduction after the YAML move (claimed; the settings in `rg-preflight.yaml` equal the removed constants in the diff); the WildChat SAD template-family breakdown; the Hub sizes of the pinned files.

Full review: not due (5/12 step reviews since `e22eaf3`; next gate: the first Stage 2 pre-registration, or the trainer smoke as the first measured training run).

## Open questions
- Whether Stage 3 fixes one N of originals per source (so both bundles are the same pool prefix length) or selects over each whole pool; the Stage 3 pre-registration should say.
