# 2026-09-22: review of R-A (claims wording, ADR-0012 R1a and R8)

**Who:** Claude Code (Opus 5.5, high), reviewer session (`/review-step`).
**Reviewed:** `c938af9` (the only commit after `afaf79d`).

## What was done

- Read the full diff of `c938af9`, its [log](2026-09-22-r-a-claims-wording.md), ADR-0012 rows R1 and R8 and the R-A session definition, STATUS and TODO.
- Recomputed the numeric-token check independently with a scratchpad script (not committed): digit tokens `\d+(?:[.,:]\d+)*`, in order, at `afaf79d` and `c938af9`.
  - Plan §1.5 55/55, §2.4 13/13, §3.4 8/8, §8 6/6; ADR-0002 60/60, ADR-0006 277/277, ADR-0010 265/265; all identical.
  - Plan-wide, the only token changes are outside the rule sections: `T-2x2` removed from the Conventions line, and the date and section/ADR references added in §0.
  - `git diff afaf79d c938af9 -- docs/decisions configs src tests experiments` is empty.
- Checked every changed literature sentence against the `verified` entries of `literature.md` (§1 correction, §3, §4, §5 Heidari, Bharadwaj & Kirk and Nayan "training law", §6 Ivanov, rows 2, 3, 13). They match.
- Rechecked two claims against the primary sources (2026-09-22):
  - Nayan et al., [arXiv:2606.23583v1](https://arxiv.org/html/2606.23583v1), RQ3 and Table 18: a logistic-regression probe keeps AUROC ≥ 0.98 on the rewrites that collapse behavioural accuracy. The plan's "logistic-probe separation survives the rewrites" is **verified**.
  - Ivanov, [AF post](https://www.alignmentforum.org/posts/tn8nKcNE4SDnDxLJj/call-for-science-of-eval-awareness-research-directions): the open problem reads "Train models on corpora with and without evals-related content and more general AI safety-related content, measure resulting eval awareness". It does not describe crossing SFT source with format. The plan's new §0 sentence is **verified**; source-table row 13 still said "Lists our experiment", which overstated it.
- Read each deviation the session flagged (§1.2, §1.5(A) consequence, §3.4 direction test, glossary baseline entry, probes.md cross-set row, README novelty). Each only narrows a claim; none touches a threshold, input or branch condition.
- Searched the plan, glossary, methods, literature, README and STATUS for remaining overclaims of the same kind.

## Edits by the reviewer (wording only; no numeric token in a rule section changed)

- `literature.md` row 13 (Ivanov): "Lists our experiment …" became what the post lists, with the note that it does not describe a source × format SFT crossing.
- `methods/probes.md` semantic-baseline row: "or the residual over surface baselines is not eval-awareness" implied that a residual otherwise is eval-awareness. It now says that a residual can reflect genre rather than evaluation context. The threshold `< 0.85` is unchanged.
- Research plan §1.4, EXP-003 row: "does post-training add signal beyond format?" became "held-out predictive signal beyond the surface baselines", so the next pre-registration does not copy the old claim into its Question.
- `README.md`: the stale "Stage 0 complete; no model has been run yet" status now points to STATUS only (AGENTS.md §8; the R-A log's follow-up).

## Outcome

**Verdict: excellent.** R-A did what ADR-0012 asks, verified it the way the ADR prescribes, and flagged its own deviations. The token check reproduces exactly. The literature restatements match verified entries and, where rechecked, the primary sources. The session left three residual overclaims (Ivanov row 13, the semantic-baseline row, the EXP-003 question), fixed above. None is a repeated correction, so no rule change.

Left as registered: H-source keeps its ADR-0002 wording, which the new operational paragraph qualifies. §2.4 "lower bounds", (C) "leading hypothesis" and §5 "the only design that causally separates" stay for R-E/R-G, as the R-A log says.

Not checked: nothing numeric beyond the token check applies to a wording session. No score, cache or manifest was read.

## Open questions

- None. Next is R-B.
