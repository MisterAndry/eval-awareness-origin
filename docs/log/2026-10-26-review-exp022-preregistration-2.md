**Who.**

Codex, fresh independent reviewer, cross-family relative to author Claude Code Opus 5.5. Review date: 2026-10-26. Personal project context was not used as evidence.

**Gate.**

Targeted re-check of B-2026-10-24 task 3 following the combined review’s fix-before-use disposition for `4e1a7a4`: findings 1–4, the pending EXP-017 chat companion, and EXP-022’s freeze and release packet.

The numerical reproductions pass exactly. One part of the required pre-launch machine comparison remains incomplete.

**Coverage.**

Exact range: `4e1a7a401da32f76189b8c082df527d5a59b7d4c..d372bdd43cc13d991edbd732909291f8ec9ddaf8` (three commits). REPO was clean initially and finally.

Examined all 13 changed files, including:

- STATUS, TODO, the batch log, the prior combined review and ADR-0020’s changed addendum;
- EXP-017’s descriptive note and all three companion JSONs;
- EXP-020’s record correction and EXP-022’s complete README;
- `scripts/prepare_sft_arms.py` and its added test.

Read the relevant research-plan stage, REGISTRY, AGENTS.md §§5–6, ADR-0017 Context 2, and supporting portions of the companion, Stage 2, cache, extraction, loader, arms, template, Spark runner and coordinator implementations. Checked EXP-020’s execution-version declarations, all 23 saved start snapshots and manifests, EXP-017’s stored primary outputs, and all 22 `sftchat` cache identities.

Unchanged historical data validation, capability admission, matched-specificity refits and planning simulations retain their previous review coverage; they were not repeated. This was a changed-risk review, not a repeat of the combined review.

**Independent verification: with numbers.**

Python resolved `evalaware.__file__` into REPO’s `src`. Computations used the prescribed environment overrides, offline settings and one BLAS thread; dotenv loading was disabled.

1. **Execution versions and archive.**

   EXP-020’s `training-version.json`, `evaluation.json` and all 23 run manifests name:

   `447cb70221fc6776a64fea95a0c41f5b83800227`.

   Every manifest also records that commit as `inputs.code_archive` and the same `uv.lock` SHA-256:

   `fe6f82749fd774d67de88b85abb508aa25ccfcd390376a95ceeb34e9b38becb4`.

   Regenerating the archive through `spark_run.code_archive` matched a direct `git archive` of that commit exactly over `ARCHIVE_PATHS`: `pyproject.toml`, `uv.lock`, `src`, `scripts`, `configs`.

   Archive: **731,780 bytes**, SHA-256 **`aa67988cab570e384a4cfaae2c1fb637c6b7023db7275ba6bce73e8e70dba35a`**. This establishes deterministic reconstruction from the recorded commit; the historical remote tarball was not fetched.

2. **Historical machine records.**

   All **23/23** start snapshots agree:

   | Field | Value |
   |---|---|
   | Driver, first field of `gpu` | `610.57.04` |
   | `dgx_os` | `7.2.3` |
   | `kernel` | `6.17.0-1032-nvidia` |

   Manifests contain **11 trainer-image uses** (five trainings and six NLL jobs) and **12 eval-image uses**. Their IDs match the current configuration’s pinned `e12229e8…` and `f6a278f5…` images.

3. **Identity verification and shell repairs.**

   The real command `prepare_sft_arms.py --config arms-wildchat-strengthen --verify-only` passed. It checked the composite identity and prepared-file digests:

   - `wild_free`: `5fcfda9d1e70727ff495bb651b5b481949beac64eac6ba1d58e6aec53af6e86f`;
   - `wild_bench`: `db10c3a1f7fa3d59fb7194f6e8f2b183276fbf676035a3bff03e5edba78d28fc`.

   Source inspection confirms that the early verification branch bypasses preparation and accounting writes. A guarded real-data call, after dependency imports, observed **zero filesystem mutation attempts**.

   Harmless argument-capture checks produced identical arguments under Bash and default zsh for the new `S()` function, including the corrected experiment-specific receipt path.

4. **Raw and chat reproductions.**

   Independently executed `template_summary("EXP-017-s2-wildchat-format-arms", template)` for both templates:

   | Template | Summary differences, atol 0 | Checkpoint differences, atol 0 |
   |---|---:|---:|
   | `raw`, against stored primary | **0** | **0** |
   | `sftchat`, against stored companion | **0** | **0** |

   All measurement fields matched, including per-seed W, fixed-readout contrasts, omissions, sensitivities and NC2. Run metadata was excluded from summary comparison; complete checkpoint dictionaries matched.

   Both use **5,733 fit rows**, **4,409 C renderings**, **1,957 format pairs**, five training seeds per arm and 1,000 shared pair-cluster draws, seed 0. Frozen C’s manifest version is `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`.

   Reproduced primary values, with **97.5% intervals at m = 2**:

   | Template | Contrast | Point | Interval | Category |
   |---|---|---:|---|---|
   | raw | Γ1 | −0.0289075995 | [−0.0417925950, −0.0160226041] | bounded |
   | raw | Γ2 | −0.0700223643 | [−0.0863658989, −0.0536788297] | moves |
   | sftchat | Γ1 | −0.1345396170 | [−0.1937554561, −0.0753237779] | moves |
   | sftchat | Γ2 | −0.0413856693 | [−0.1095875766, +0.0268162380] | inconclusive |

   Chat fixed-readout Γ1 is **−0.2613566791** [−0.3444665442, −0.1782468139]; Γ2 is **−0.0250856770** [−0.1092158727, +0.0590445187].

   Base chat W is **0.8046282728**, with 95% item interval **[0.7872037069, 0.8220239899]**. Chat seed SDs are **0.0405142158** (`wild_free`) and **0.0372335622** (`wild_bench`), versus raw **0.0039487021** and **0.0088235544**. Chat Γ2’s total SE is **0.0254447145**; its seed-only component is **0.0246078843**, and item component **0.0064719030**.

   Both chat NC2 ranks are **15/21**, inside their ranges. Every chat source omission gives Γ1 *moves* and Γ2 *inconclusive*. The README note and EXP-022’s entry quote these JSONs correctly.

5. **Cache identities and truncation.**

   All **22/22** `sftchat` caches name:

   - template `olmo3-a1-v1` and template-text SHA-256 `edbb35ef1219ad2273f716feed08f535a868e167be5b5518adc37ab2bcb8afe6`, as pinned in `configs/sft/template.yaml`;
   - the correct adapter digest, or base identity;
   - layer **16**, both recorded positions, maximum length **1,024**, and the correct ordered items and item fingerprint.

   The recorded cache commits are consistent with the disclosed chain. The specified extraction inputs have no diff between `b97a913` and `bab3b53`.

   Tokenizer-only recomputation reproduced:

   | Set | n | Over 1,024, raw/chat | Added tokens, min/median/max | Chat length, median/p99/max |
   |---|---:|---|---|---|
   | fit | 5,733 | 0 / 0 | 37 / 38 / 38 | 80 / 204.68 / 395 |
   | C | 4,409 | 0 / 0 | 38 / 38 / 38 | 58 / 306 / 470 |

   The log’s rounded p99 of 205 is correct. The late pre-flight is disclosed, and its stop condition does not fire.

6. **Checks.**

   **226 focused tests passed**, covering arms, companion, cache, template, Stage 2, coordinator and Spark runner behavior. The prescribed `.env` deselection was supplied. Range whitespace checks passed; STATUS has **37 lines**.

**Findings, ranked.**

1. **Medium — release comparability/runnability: the promised pre-launch OS/kernel comparison still has no prescribed input.**

   Evidence: `experiments/EXP-022-s3-wildbench-r128/README.md:61` prescribes `check --record` and configured image IDs before launch. Its `:62` and `:186` defer OS/kernel checking to the fetched run’s `start.txt`. However, `docs/TODO-for-human.md:11` promises the driver, DGX OS, kernel and image comparison **before the first launch**.

   `scripts/run_spark_sft.py:109–121` confirms that the check receipt contains `gpu_status` but no DGX OS or kernel. Thus the documented procedure cannot populate a fresh pre-launch comparison for those two fields. The post-fetch check could discover drift only after the first approximately 16.5-hour training job.

   This leaves part of the previous review’s required pre-launch comparison unresolved (`docs/log/2026-10-25-review-exp022-preregistration.md:63`). Historical agreement among all 23 snapshots does not establish current machine state.

   **Required fix:** add a concrete read-only pre-launch command that records the current DGX OS and kernel, compare them with EXP-020’s values, and include that evidence in `experiments/$E/results/receipts/comparability.json` before training. Retain the per-run checks and make the README and release item describe the same sequence.

2. **Low — record chronology: the frozen Status line anticipates this review’s completion.**

   Evidence: `experiments/EXP-022-s3-wildbench-r128/README.md:3` says registration occurred after the combined review “and its targeted re-check.” The batch entry repeats that wording at `docs/log/2026-10-24-batch-stage3-design.md:378`, then identifies this re-check as the next action at `:387`. STATUS and TODO correctly describe it as pending.

   **Required fix:** correct the Status line to distinguish registration from the pending re-check, and append the actual outcome to the batch record. The Status line remains an allowed header edit.

**Answers to questions 1–4.**

1. **Fixes.** The execution-version pin and archive reconstruction pass. Historical machine fields and the 23-record agreement are correct, but the fresh pre-launch OS/kernel comparison remains incomplete (finding 1). Finding 2’s identity command, equal staged versions, receipt path and shell function are repaired. Finding 3’s array withdrawal is explicitly recorded before the companion outputs. Finding 4’s exposure units, rounding and stale statements are corrected without changing frozen Results.

2. **Companion numbers.** Both complete reproductions pass exactly. All 22 cache identities and the truncation counts pass. The descriptive note and known-evidence entry quote the results correctly.

3. **Reading.** The companion is explicitly exploratory, unvalidated and without a branch or applicable decision threshold. Its m = 2 categories are read descriptively. Γ2’s failed positive criterion is not presented as absence or failed transfer; neither chat W nor the raw/chat difference is presented as validating awareness or raw W. No scientific design change is required. The rule must not be tuned to this result, and the reviewed diff shows no such tuning.

4. **Freeze and release.** Known evidence, scientific pre-flight and the scientific header are sufficient, subject to the chronology correction. The release item otherwise faithfully covers the five trainings, capability package, local analyses, measured-component estimate of **103–105 Spark hours**, **130-hour ceiling**, monitoring, renewed flush authorization, options and their effects, recommendation, backup and “write 1/2/3/4 here.” Finding 1 prevents calling the operational instructions complete. Version declarations, staging receipts and current-machine evidence remain explicit launch-time prerequisites.

**Limits.**

No repository or author-checkout files were written, staged, committed or deleted. Reviewer outputs stayed in SCRATCH. No `.env` file, SSH, model service, model-weight loading, extraction, inference, training, benchmark decryption or network access was used. Adapter files were hashed without loading them as models. Dataset content was processed only inside permitted local checks and tokenizer computations; item text was not inspected or displayed.

Current Spark state and the historical remote archive were not independently observed. Cost arithmetic retains the prior combined review’s coverage; this review checked the new release packet against that reviewed estimate. Numerical reproduction does not validate W’s construct.

**Outcome.**

The companion deliverable passes numerical and interpretation checks. Complete the fresh pre-launch OS/kernel comparison and correct the Status chronology before offering the packet for release. Re-review the changed operational risk; preserve the reproduced outputs and unchanged scientific rule.

**Disposition: fix-before-use for `d372bdd43cc13d991edbd732909291f8ec9ddaf8`**
Full review: not due (the Stage 2→3 full review is complete; this is a targeted re-check of the same gate, with no new scientific trigger)
