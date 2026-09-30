# 2026-09-30: batch — ADR-0023 adoption and P1 rewrite repair

Append-only batch log (AGENTS.md §5). Independent reviews and decisive runs keep their own records; this log links them.

## Batch authorisation

- **Source.** Owner ticks W1, P1, S1 in `docs/TODO-for-human.md` and the owner's chat prompt of 2026-09-30 (Russian; paraphrased here): apply only the explicitly selected parts; update the affected rules and future plans consistently, keeping historical Results, thresholds, manifests and `configs/sft/recipe.yaml`; under W1/P1/S1 start the authorised package: acceptance of the changes, a check of CLI handoff, and bounded rewriter development on spent data; prepare one fresh final check and the mandatory independent review before it is launched; weigh precision and the D8 risk together; continue authorised engineering tasks without manual report copying; training is released by a separate owner decision on a ready packet with measured cost.
- **Objective.** Adopt ADR-0023 W1/P1/S1; verify CLI handoff; develop the SFT rewrite path within the P1 envelope (`methods/datasets.md` §5.2.2); freeze one candidate; write the final-check plan; obtain its independent review; then run the one fresh final check with a fresh blind reader and an independent result review. If it passes, the authorised engineering continues (bulk block sizing and build; local trainer, capability and statistics work) up to the training-release packet.
- **Scientific boundaries.** No training and no OLMo scoring. No change to thresholds (precision ≤ .15, swaps ≥ .80, D8 ≥ .80), the recipe, frozen Results, manifests, the rewriter/judge models (ADR-0022) or `sft-serving-v1`. Spent originals (pilot ranks 0–99) never enter a final set; fresh ranks 100–489 are not sent or read before the final plan is frozen and reviewed. One final check only; a failed final returns an owner packet.
- **Data on each machine.** WildChat originals, renderings and responses: local `data/` (gitignored) and the Spark in 0700 directories, deleted after the run family (ADR-0021 S5). Blind reader: fresh Claude Code sessions (the provider that read the v1 pilot items). The Codex reviewer reads repository files and aggregates; it may run package code on local data but receives and prints no item text. No new external data flow.
- **Resources.** Spark serving only, sequential with nothing else. Development ≤ 600 rewrite requests plus filters/judging, ≤ 2 working days. The final check's request cap is fixed in its plan.
- **Model roles.** Coordinator and worker: Claude Code, Opus 5.5 (this session). Independent reviewer of the final-check plan and of the final result: Codex `gpt-6-astra` xhigh through `codex exec` (fresh). Blind reader: fresh `claude -p` sessions, Opus 5.5, without the key or any per-item verdict.
- **Stop conditions.** Envelope exhausted without a candidate meeting the §5.2.2 heuristics; a reviewer disposition `owner-decision`; a failed final check; any need to change a threshold, model, recipe, data permission or cost envelope; Spark free-machine or disk checks failing (wait, then stop if persistent).

## Entries

### 2026-09-30 — adoption and CLI check (Claude Code, Opus 5.5, xhigh)

- **W1 applied:** AGENTS.md §5 replaced; §2, §4 rows and §11 aligned; ADR-0009 addendum; both review skills (Codex skill local, metadata kept explicit-only). Consistency tests unchanged (45-line STATUS check kept).
- **S1 applied to future clauses:** ADR-0020 amendment S1 (pointers at D1, D13, order step 5), ADR-0021 addendum, ADR-0022 schedule pointer, research plan §2.2/§2.4 and the stale budget line, datasets §5.2 item 7. The 21-run plan remains as history.
- **P1:** development envelope, spent/fresh boundaries, caps and the language eligibility rule written in `methods/datasets.md` §5.2.2 before any development request. The failed-pilot TODO item is closed as superseded by P1. `sft_sources.response_language_table` (+ tests) and `scripts/build_sft_language_table.py` build the eligibility table (digest `fb5d7acc…`).
- **CLI handoff check (harmless, read-only).** Both clients answered a schema-constrained read-only task in a fresh non-interactive session and changed no file (`git status` identical before and after):
  - Claude Code 2.1.285: `claude -p … --model sonnet --output-format json --json-schema … --allowedTools Read "Bash(git rev-parse:*)" "Bash(wc:*)" --disallowedTools Edit Write NotebookEdit --no-session-persistence`; success in 3 turns, 10.5 s, USD 0.11; structured output correct (45 lines, first heading, HEAD `db3b256`).
  - Codex CLI 0.159.2: `codex exec -C <repo> --sandbox read-only --ephemeral --output-schema … -o <file> "<prompt>" < /dev/null`; model `gpt-6-astra`, effort xhigh by default; output correct. Without `< /dev/null` the non-interactive call waits for stdin indefinitely (first attempt killed after 10 min).
  - Not tested: unattended long jobs, write-enabled reviewer launches (tested when first used), scheduled tasks.
- **Spark.** Free-machine and disk checks pass (529 GiB free disk, 113 GiB available memory, no GPU process, no container of ours).
- **Next:** candidate `sft-rewrite-v2` config and the development runner; then development requests.

### 2026-09-30 — development runner and candidate v2 (Claude Code, Opus 5.5)

- **Code** (`feat`): `SFTRewriteConfig` gains `stage` (output directory), `eligibility` and `base` inheritance (deep merge, so a candidate differs from v1 only where it says); the pilot plan gains `window`, `swap_window`, `manual.accepted_target`, `stop.d8` and `controls.valid_pairs`. `sft_pilot_run`: `eligibility`, `select_sent` (main/swap roles), `set_a` (first N accepted in pilot order; R drawn up to its last rank), swap partners excluded from ranks before the panel's end, criteria/congruence calls only for main originals, D8 readiness in the decision, sizing on the eligible pool. `sft_rewrite`: `nearest_other(exclude=…)`, `d8_readiness_rule`, `pilot_decision(d8=…)`. Tests cover each rule.
- **Backward compatibility.** `report()` on the v1 pilot directory reproduces every field of the stored `report.json` exactly (one new field, `set_a` = 47); written to the scratchpad only.
- **Candidate 1** `configs/sft/rewrite-wildchat-dev-v2.yaml` (`sft-rewrite-v2`), committed before its requests: detail rules, request form kept, no translation, fragment completion in `to_benchmark` only, non-verbatim benchmark stem, literal style. 91 eligible spent originals, 182 rewrite requests, pass 1.
