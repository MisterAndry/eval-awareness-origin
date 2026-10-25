**Who.**

Codex, fresh independent reviewer, cross-family relative to author Claude Code Opus 5.5. Date: 2026-10-25. Personal project context was not used as evidence.

**Gate.**

Targeted re-check of the design-packet fixes following the fix-before-use review of `7c492d5`, under AGENTS.md §5.

**Coverage.**

Range: `7c492d504bccbfa807c013d1bda61b0cb807c95e..02a3061145f764602e0018ebf2201ea181773306`, one commit.

Read all six changed files, the prior packet review, relevant full-review requirements, AGENTS.md, research-plan §5, ADR-0020 controls, and EXP-019 Results/Conclusion/Next.

`git diff --stat` confirms documentation-only changes. Audit code, tests and saved outputs are unchanged; the EXP-020 README change is confined to its descriptive interpretation below frozen Results. REPO was clean initially and finally. No repository or author-checkout files were written.

**Verification.**

- **Selection-dependent inference:** batch-log lines 151–154 distinguish reused descriptive evidence, the prospective arm/test and any selection-aware claim; conventional intervals alone are explicitly insufficient. The requirement extends to routing after option 1. TODO line 12 carries the non-blind limitation and links the detailed packet. Both documents offer 1b. Its ten fresh rank-128 runs correctly cost **200–210 h**, using the reviewed 20–21 h unit price.
- **EXP-019:** ADR-0026 lines 18–19 now identify **stem − free**, category **small**, reject a no-effect interpretation, and condition scaffold-plus-interaction attribution on platform/rendering additivity. They do not isolate the scaffold from its interaction. The linked README retains the required estimates, intervals, three seeds per arm and n = 1,957 (`:119`, `:121`, `:142`, `:181`, `:185`). This substantively satisfies finding 2 without duplicating numbers, consistent with AGENTS.md §8.
- **Cost wording:** the invented “months apart” duration is replaced by historical dates and an unspecified future start. Ten-seed arithmetic is correct: **40 × 20–21 = 800–840 h**, **35 × 20–21 = 700–735 h**, and **40 × 11.3–11.8 = 452–472 h**. The named EXP-020 free and EXP-017 benchmark SD bounds give seed-only SE **.0105675**; EXP-017’s two bounds give **.0083837**.
- **Other answers:** C2 explicitly treats the accounts as competing, not separately identifiable components. C5 specifies a minimum requirement, comparison/error-rate rule, adequate matched-control support and item/seed uncertainty treatment. Batch-log and README rung wording now acknowledges differing targets and headroom. Prices identify the core capability package; responder robustness, GSM8K and black-box work remain explicit pre-release choices.
- **Prerequisites and records:** option 1 retains registration, reviewed configuration, namespaced runs/caches, owner release, platform checks, digest-checked re-staging and S5 cleanup requirements. STATUS, TODO, ADR and the latest batch disposition agree. The successful rerun’s coverage summary matches the stored review. STATUS has **37 lines**. **Four consistency tests passed**, with the specified environment-value test deselected; range whitespace checks passed.

**Findings, ranked.**

1. **Low — ambiguous failed-attempt custody wording.** `docs/log/2026-10-24-batch-stage3-design.md:162` says the prompt, log and worktree “were kept” and also that the worktree was removed. **Required editorial fix:** distinguish retained prompt/log artifacts from the removed worktree, or state the retention/removal sequence. This does not block the owner packet.

**Limits.**

Unchanged numerical reproductions were not repeated; arithmetic used the previously reviewed unit costs and SD bounds. The stored review cannot independently establish the failed launcher’s timestamps, exit status or VPN/403 cause; raw launcher logs were not accessed. No dataset item text, `.env`, model weights, SSH, model service or network was used.

**Outcome.**

All material fixes are satisfied. The packet can proceed to the owner’s ADR/option decision; registration, review and release remain prerequisites to training.

**Disposition: pass for `02a3061145f764602e0018ebf2201ea181773306`**
Full review: not due (the Stage 2→3 full review is complete; this range repairs the same packet without introducing a new scientific trigger)
