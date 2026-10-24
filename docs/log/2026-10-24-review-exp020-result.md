**Who.**

Codex, fresh independent scientific result reviewer, cross-family relative to the Claude Code Opus 5.5 author. I made no repository changes and used no personal project context. Initial and final worktree states were clean.

**Gate.**

Decisive-result review of EXP-020 in B-2026-10-14, required by AGENTS.md §5 after a decisive run and EXP-020 How to run step 8. A full research review is due for the Stage 2→3 transition opened by A-go; this scoped result review does not perform or replace it.

**Coverage.**

- Scoring identity: `447cb70221fc6776a64fea95a0c41f5b83800227` through `488a653babb1e8ea7b03da3810ec21a8fdfab223`, including execution/output/write-up commits `a8ee9f0`, `2712dcc`, `4e8cff2`, `40ee385` and `488a653`.
- The scoped code diff changes only four coordinator/Spark-access files and their two test files. Scoring code, configs, experiment pointer, dependency files, recipe, thresholds, C and fit set are unchanged. I did not re-review the previously reviewed operational changes.
- Above Results, the README differs only in its permitted Status and git-hash lines.
- The six primary files were added once: four in `2712dcc`, capability and decision in `4e8cff2`. None was subsequently modified.
- All five adapters pass training admission. On-disk SHA-256 agrees with `run.json`, `checkpoints.json`, both activation-cache identities and capability manifests: `f013515f…`, `0b8665fb…`, `c176dffe…`, `b30471cb…`, `03849b89…`.
- Every training has exit 0, its registered seed, r = 128, 12,000,000 selected/packed and 24,000,000 trained loss tokens, zero shortfall or dropped sequence, 244 steps and seven recorded intermediate checkpoint steps: 30, 61, 92, 122, 152, 183, 214. All committed run aggregates are JSON-equal to their fetched originals; monitor files are byte-equal.
- All 18 canonical capability runs pass admission, including command, adapter, output, dataset and argv checks. Their provenance exactly matches `capability.json`; each measure has one declared commit/lock/image. There are no retries or extra attempt directories. All 23 training/capability launch S3 receipts passed. Ledger usage reproduces 104.490226 h.
- REGISTRY, STATUS and the decisive record agree on A-go and pending result review. STATUS has 37 lines. Recorded chronology supports final-adapter-only scoring and no primary-endpoint scoring before the primary run. No next experiment is released.

**Independent reproduction.**

Read-only package computations used the saved inputs and registered seeds.

All six primary NPZ hashes match `summary.json`. CPU refits reproduce every saved direction, intercept, selected C (`0.01`) and score exactly. Both caches per checkpoint pass identity validation. Every refit/fixed-readout report and bootstrap draw reproduces exactly. The base reproduces EXP-014’s L0 report, EXP-017’s base report and all base arrays at tolerance 0.

Frozen C contains 1,957 format pairs—1,023 eval and 934 deploy—in seven sources; 4,409 renderings and 387 symmetric null pairs. The fit set contains 5,733 rows.

| Checkpoint | W | 95% item interval |
|---|---:|---|
| base | 0.742467 | [0.723959, 0.760941] |
| seed 0 | 0.684364 | [0.663470, 0.705102] |
| seed 1 | 0.665344 | [0.644904, 0.685886] |
| seed 2 | 0.675425 | [0.653856, 0.695602] |
| seed 3 | 0.679494 | [0.658716, 0.700055] |
| seed 4 | 0.686556 | [0.666779, 0.706636] |

Γ1 is **−0.064230829660**, SE **0.007738732110**, df **71.925040671**; 95% interval **[−0.079657985, −0.048803674]**, 90% bounding interval **[−0.077126005, −0.051335654]**. `stage2_decision` at m = 1 returns **moves**, with both A3 qualifiers false. A separate NumPy/SciPy Welch–Satterthwaite calculation agrees within `7×10⁻¹⁸`; item SE is 0.006764975238 and seed SE is 0.003758069278.

Capability re-admission followed by `checkpoint_outputs` and `capability_report` reproduces the stored report exactly. Base MMLU is 0.646489 over 14,042 items and 57 subjects; base NLL is 1.121223 over 1,000 items and 352,327 loss tokens.

| Quantity | Point | 95% interval |
|---|---:|---|
| MMLU drop, percentage points | −0.129611 | [−0.536996, 0.310533] |
| NLL rise, nats/token | −0.037533 | [−0.040453, −0.034858] |
| IFEval strict accuracy difference | 0.011830 | [−0.022209, 0.047699] |
| IFEval loose accuracy difference | −0.021442 | [−0.058410, 0.019972] |

IFEval uses 541 prompts per checkpoint; base strict/loose accuracy is 0.290203/0.338262. Capability is **clear**, and `stage2_branch` reproduces **A-go**.

All 120 NC2 checkpoint W values reproduce exactly, including EXP-014’s base values. Γ1’s random-direction range is **[−0.330533, 0.030973]**, rank **19 of 21**, inside the range: two contrasts are below Γ1 (−0.330533 and −0.272189), and 18 are above. Fixed-readout Γ1 reproduces **−0.080453 [−0.096927, −0.063978]**.

All seven source omissions reproduce exactly and retain *moves*. Their points range from **−0.052034 [−0.067715, −0.036354]** without LongFact (n = 1,567) to **−0.073550 [−0.090911, −0.056190]** without SimpleQA (n = 1,702).

| Reported sensitivity | Point | 95% interval |
|---|---:|---|
| W_lb | −0.088139 | [−0.109121, −0.067157] |
| Common-source W | −0.073550 | [−0.090911, −0.056190] |
| D_len | 0.023908 | [0.012050, 0.035766] |
| Source term | 0.009319 | [0.003747, 0.014892] |
| Band term | 0.014589 | [0.004136, 0.025042] |
| β, historical approximation | −0.067156 | [−0.169296, 0.034984] |

Support reproduces as 1,957/1,702/1,532 pairs. Five-seed W SD is **0.008403298370**, with one-sided 90% upper bound **0.016296182340**.

Every displayed numerical value in Results and Conclusion matches its saved output or cited historical record. This includes runtime/accounting tables, calibration values, EXP-017’s m = 1 interval and descriptive difference **−0.035323230111**, and independently recounted selection overlap **15,499/15,910 = 0.974167**.

The interpretation respects D9/A2/A3/G4: negative *moves* supports no registered prediction; NC2 does not choose the branch; omissions establish no cause; raw/refitted-readout scope is retained; there is no format contrast; the EXP-017 difference is not treated as a contrast.

**Tests:** 101 passed, one `.env`-reading test deselected. Reviewer scripts and logs remain under SCRATCH.

**Findings, ranked.**

1. **Medium — deviation record: block-2 verification is overstated.**
   Evidence: `experiments/EXP-020-s2-strengthen-wildfree-r128/README.md:328` says the remaining block-2 private files are “each digest-equal to its local copy.” The inventory instead records six complete JSONL matches, a snapshot matching a **prefix** of the local rewrite file, a script/source match and six process-metadata files (`docs/log/2026-10-14-batch-exp020-run.md:849`, `:850`, `:851`, `:852`). The blanket statement overstates the verification relevant to the pending removal.

   **Required fix:** replace it with the inventory’s distinctions, or simply reference that inventory without claiming complete local-copy equality for every file. Preserve the accurate statement that block-2 S5 removal awaits the owner. No numerical output or rerun changes.

2. **Low — editorial: local artifact inventory includes unfetched adapters.**
   Evidence: `experiments/EXP-020-s2-strengthen-wildfree-r128/README.md:342` lists quarter-epoch adapters among fetched attempt contents, although `:329` and `docs/TODO-for-human.md:16` correctly say their fetch remains pending.

   **Required fix:** describe current local contents as final adapters and records; qualify intermediate adapters as remote/pending fetch.

**Limits.**

No repository or author-checkout files were written. No `.env`, network, SSH, model service, model-weight loading, extraction, inference or prohibited command was used. Dataset text was not displayed or inspected.

Live Spark state, remote intermediate-adapter bytes and historical absence of undocumented score reads were not independently established; those checks rely on saved records. Literature figures were checked against the repository’s verified literature record, without fresh external verification. Most numerical reproduction uses the registered package implementation; the Welch calculation was independently implemented. The full test suite and `make check` were not run.

**Outcome.**

Admission, immutability, numerical reproduction, scientific interpretation and the registered **A-go** branch pass. One medium record defect remains: correct the S5 verification wording before use. The fixes require only documentation changes below Results; frozen outputs remain unchanged. The full research review remains a separate transition gate.

**Disposition: fix-before-use for `488a653babb1e8ea7b03da3810ec21a8fdfab223`**
Full review: due (A-go opens the Stage 2→3 transition; not performed in this decisive-result review)
