# 2026-09-22: R-A, narrow the claims wording (ADR-0012 R1a, R8)

**Who:** Claude Code (Opus 5.5, high)
**Scope:** research plan §0, §1.2, §1.5(A)/(B), §3.4 (the ADR's "§5.4"); glossary; `methods/probes.md` §4; `literature.md` §9; `README.md`. No experiment, code, config, threshold or result.

## What was done

Wording only, as listed in ADR-0012's "Repair plan" (R1a and R8) and the [review](2026-09-22-review-research-from-start.md) findings R1 and R8.

- **Research plan §0.**
  - Question: "how much of that representation is just benchmark format" became "how far does the measured separation track benchmark format rather than the evaluation context" (R1: no proportion).
  - Hypotheses: the ADR-0002 wording is kept verbatim. A new paragraph reads them operationally: a hypothesis is supported when its registered rule fires, no rule estimates the fraction of awareness that is format, and a failed positive-signal threshold or non-transfer shows neither absence nor format as the cause.
  - "What is new" rewritten (R8). Source for each sentence, all `verified` in `literature.md`:
    - SFT rise in OLMo-3, dependent on readout, template and dataset: §1 summary correction (2026-09-22), §5 Heidari ("increases significantly after the SFT step") and Bharadwaj & Kirk ("increased substantially by SFT"), rows 4 and 11.
    - Instruction tuning raises AUROC within families: §5 Nayan "training law", row 2.
    - Devbunova: single-contrast probe fails on the decorrelated cells, the decorrelated pairing classifies them: §4 (94.5%/0% vs 7.2%/100%), §1, row 3.
    - Nayan: behavioural detection collapses under format transplant, logistic-probe separation survives rewrites: §§3–4, §1 correction (Nayan RQ3, Table 18), row 2.
    - The chronological rise motivates the intervention and does not isolate data composition: review R8 and `literature.md` §5 (Bharadwaj & Kirk entry); our inference, not a literature claim.
    - Novelty: "we did not find such a study among the sources of literature.md as of 2026-09-22; that list is not a systematic search". I re-read the source table (rows 1–35) today. This is a statement about that list, not a new literature claim.
    - Ivanov (2025): the open problem is now quoted as §6 states it ("train models on corpora with and without evals-related content … measure resulting eval awareness"), row 13. It no longer says Ivanov lists "it", meaning this exact crossing.
  - Primary measurement: one sentence added. The difference compares two scorers' predictive performance; it does not remove surface information or split awareness into parts.
  - Conventions line: "residual" no longer says "on T-2x2"; it points to the held-out primary version and the glossary.
- **Research plan §1.5.**
  - (B): four sentences, no digits. Reframe selects a workflow; it does not show absent awareness, format as the cause, or a share. It names the alternatives that predict the same outcome (review R1), and says that failing LPO is not an equivalence test.
  - (A), not named in the ADR table: its consequence was "a transferable signal beyond surface features exists". It now reads "the probe transfers …, out-predicts the registered surface baselines there, and post-training adds to it", plus one sentence that beating a finite baseline set does not by itself identify awareness. This is review R1 ("beating a finite baseline set does not identify awareness specifically") and ADR-0012 Consequences bullet 1.
- **Research plan §3.4** (the ADR's "§5.4"; the file's `## 5.` holds `### 3.4`).
  - "H-format: eval-awareness ≈ format. Causal confirmation of Devbunova/Nayan" is narrowed: the format manipulation moves the probe measure and source stays within the bound. The outcome extends the reported format confound to a training intervention and confirms neither that their results show awareness to be format nor that awareness is format in general.
  - H-source now reads "changes the probe measure" instead of "induces eval-awareness".
  - The direction test now reads "the probe direction follows format rather than source in these arms".
- **Research plan §1.2** (not in the table; the same R1 point): "a probe that does not beat these has learned nothing beyond layout" is replaced. It now says: no measured predictive advantage over layout, the probe may still encode more, and beating the baselines is not evidence of awareness.
- **Glossary.** "Residual eval-awareness" is defined as a comparison of predictive performance (the name is historical). A positive residual shows neither that surface information has been removed nor that the remainder is awareness; a small residual does not show that the model encodes only surface features. "Surface-feature baseline" no longer says beating it lets a probe "claim more than format detection".
- **`methods/probes.md` §4.** It had no interpretation paragraph, so this session added one after the controls table. It covers:
  - residual and post − base as comparisons, not decompositions;
  - the alternatives that also explain non-transfer;
  - labels that mark corpus provenance, not model belief;
  - rules that select workflow branches;
  - negative claims, which need a pre-registered equivalence or sensitivity bound.

  The cross-set-transfer row no longer claims to show "context or layout". The random-direction row is left to R-B (R3).
- **`literature.md` §9 "Known"** is aligned with the corrected §1, using §§3–5 entries only. The Bharadwaj & Kirk share is now given as 21% of the SFT responses to 6 735 selected safety prompts. The link between SFT targets and model behaviour is stated as a co-occurrence, not "predicts". "Requires the 2×2 design" became "requires an intervention crossing source and format; Stage 3's design is to be revised (R2)". No new source, URL or status was added.
- **`README.md`** (not in the table; the same R8 claim): "Nobody has run this ablation" now reads as the plan's bounded statement.
- **TODO:** commits the owner's edit to the manifest-backup item ("same"), which replaces the reviewer's reading of "save". STATUS Blocked updated.

**Numeric-token check** (R1a verification). A scratchpad script (`numeric_tokens.py`, not committed) extracts the digit tokens (`\d+(?:[.,:]\d+)*`, in order) of research plan §1.5, §2.4, §3.4 and §8, and of the whole of ADR-0002, ADR-0006 and ADR-0010. It compares them at `HEAD` (`afaf79d`) and in the working tree. Result:

```
plan §1.5: 55 tokens before, 55 after, identical; text changed
plan §2.4: 13 tokens before, 13 after, identical; text unchanged
plan §3.4: 8 tokens before, 8 after, identical; text changed
plan §8: 6 tokens before, 6 after, identical; text unchanged
ADR-0002: 60 / 60 identical; text unchanged
ADR-0006: 277 / 277 identical; text unchanged
ADR-0010: 265 / 265 identical; text unchanged
```

The token diff is empty. Sentences added inside the rule sections contain no digits. Outside them, §0 gains only dates and section/ADR references (2026-09-22, §§1 and 4, §6, ADR-0012).

## Why

STATUS Next step 1 (R-A) under ADR-0012, accepted with option 1 (repairs first).

## Outcome

- The plan, glossary, methods and literature summary no longer read Reframe, non-transfer or a small residual as absence of awareness, as format being the cause, or as a share of awareness that is format. The novelty claim is bounded by the bibliography that was checked.
- No threshold, rule number, branch or result changed. EXP-013 keeps branch 3; only the claims attached to it are narrower.
- Deviations from the ADR table, all in the direction of R1/R8 and wording only: §1.2, §1.5(A), the §3.4 direction test, the glossary baseline entry, the probes.md cross-set row, and `README.md`. The reviewer should check these sentences too.

## Open questions / follow-ups

- `README.md` still says "Stage 0 (bootstrap) complete; no model has been run yet", which is stale and duplicates STATUS (AGENTS.md §8). Left untouched to keep this session to R-A.
- §2.4's calibration "lower bounds" and (C) "H-format becomes the leading hypothesis", and §5's "the only design that causally separates", are left to R-E and R-G (R7a, R2). The plan's review notice covers them until then.
- Next: R-B.
