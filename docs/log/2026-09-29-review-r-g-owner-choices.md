# 2026-09-29: Step review of the R-G owner-choice recording (ADR-0020 acceptance)

**Who:** Claude Code (Opus 5.5, xhigh). The reviewed session was Codex (GPT-6), so this review is by a different model family.
**Scope:** `9238585..21cafd8`: the owner's ticks in `732c6c9` and the plan session in `21cafd8`. Starting HEAD was `21cafd8`; `git status --short` was empty. This is a step review of a design acceptance; there is no experiment ID, run or new checkpoint score.

## What was done

- Read STATUS, the Stage 2/3 sections of the plan, TODO, the session log and both commits in full. Compared ADR-0020's Status, D3/D4/D8/D11/D13, Decision and Consequences, and the plan and methods changes with the owner's committed answers. Read the Outcome of the two preceding step reviews.
- Checked the `.env` question without printing a value. A scratch script compared every `.env` value, and its `/`-separated pieces of 8 or more characters, with every committable file, and printed only key names, file names and booleans. It also compared the judge endpoint host with the DGX SSH host.
- Re-verified the public rewriter model on the Hub API and its model card at the recorded revision, including the upstream licence. Recorded the result in [literature.md §7](../literature.md#7-templates-for-a-fair-data-composition-ablation).
- Checked the existing judge settings (`configs/datasets/heldout-sources-v2.yaml`) and which judge T-format C inherits (`configs/datasets/t-format-c.yaml`).
- Added a dated reviewer note to [ADR-0020](../decisions/ADR-0020-symmetric-sft-intervention-design.md), one owner item to [TODO](../TODO-for-human.md) and a Blocked item plus pilot conditions to STATUS.

## Why

STATUS Next step 1 of the previous snapshot asked a plan session to turn the owner's Q1–Q4 answers into one accepted design. A design acceptance fixes what every later build implements, so the review checks that the recorded choices match the owner's and can actually be built.

## Outcome

**Verdict: good.** The recording is faithful. The ticks are 1/1/1/1 and "1, yes"; the chat clarifications (reuse the served judge, no finite DGX time cap) are marked as chat clarifications in TODO and Decision, and the owner's report of the session repeats both. The plan (§§2.2, 3.1–3.3) and methods (datasets §§3–6, SFT recipe, compute) follow D1–D13; run counts and costs have their single home in D13. The session added no rule, threshold or score. It did not change the recipe or start the DGX plan. The findings concern whether the selected rewriter route can be built as written:

1. **The served-id conflict is written into D4.** The `.env` served identifier equals the public repository id exactly. The tracked documents avoid the exact-match `.env` check only by spelling publisher and model separately. D4 also requires the served revision to be pinned in validated YAML, which would then fail `make check`. The session reported the split openly, and the owner had asked for the public identity to be recorded, so this is not a leak. It is a conflict between two rules that the next build would meet. The new TODO item offers alias, allowlist or split, and recommends the alias.
2. **Decoding settings are unaddressed.** The card says Qwen3.6 thinks by default and recommends sampling; D4 fixes greedy decoding. The judge's existing settings (temperature 0, thinking off, 80 output tokens) do not cover long rewrites. STATUS now requires the pilot to pin the thinking switch and `max_tokens` and to count looping or truncated outputs as a loss.
3. **The same-model validation has no stop rule.** D4 predefines the sample's strata and failure cases, but not n or the error criterion that stops bulk rewriting. STATUS and the ADR note now require both to be fixed before any pilot output is read.
4. **Minor.** C's acceptance used the same served judge, so Γ2 crosses generators but not judges. The coupling is plausibly weak, because the judge checks content, not register, but it is unmeasured; the note asks the pre-registration to name it.

| Check | Result and boundary |
|---|---|
| Repository | `make check`: Ruff clean, 375 tests passed, before and after the edits. STATUS has 43 lines. Tracked `data/` and `artifacts/` hold only the permitted READMEs and sample placeholder. The diff has no dataset text, credential or endpoint. The only `.env`-derived string in tracked text is the model part of the public id (ADR-0020, literature), as finding 1 describes. |
| Public model | Hub API (repository as named in literature §7): head `1c3f884b…` matches the recorded snapshot; `apache-2.0`; base `Qwen/Qwen3.6-35B-A3B` (Apache-2.0 LICENSE text); 22.06 GiB in 18 files. Card line 31 states the UltraChat calibration. Verified at that revision; the served weights' revision was not attested. |
| Hosts | The judge endpoint's host differs from the DGX SSH host by name. This does not prove they are different machines; the DGX plan should confirm whether rewriting and training share hardware. |
| Numbers | D13's 105–231 h equals 21 × 5–11 h (4.4–9.6 days). No other number was introduced; the pre-flight numbers were reproduced by the previous review and not recomputed here. |

Not checked: the server itself (the owner reports it may be unavailable; no request was sent), rewrite or judge quality, the chosen model's behaviour under greedy decoding, and any SFT pool.

Full review: not due (2/12 step reviews since `e22eaf3`; next gate: the first Stage 2 pre-registration or the first measured training run).

## Open questions / follow-ups

- Next session: the separate DGX plan (STATUS Next step 1). It needs neither the rewriter server nor the new TODO item.
- Before the rewriter pilot: the TODO server-identity item, a pinned served revision, the thinking switch and `max_tokens`, and a manual-validation n and stop criterion written before any output is read.
- Capability protocol (later): perplexity on held-out WildChat is read against arms trained on WildChat responses, so its "perplexity rises" clause needs an arm-aware comparator when the protocol is specified.
