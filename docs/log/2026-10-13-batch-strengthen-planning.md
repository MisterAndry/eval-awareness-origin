# 2026-10-13: B-2026-10-13 "strengthen planning": the registered Strengthen step to a release-ready packet

**Who:** Claude Code (Opus 5.5), batch writer and coordinator (AGENTS.md §5); sole writer of this checkout.
**Scope:** EXP-017's registered branch B-strengthen. Planning and build of EXP-020 (rank 128, twice the loss tokens), a rank-128 engineering smoke, one combined Codex review and a release packet. No measured training, rewriting, judging or serving.

## Owner decision (chat, 2026-10-13)

- **First TODO item answered 1** (plan the registered Strengthen step). The owner's mark was in the working tree, uncommitted, at the start of this batch; it is committed with this record.
- **Design decisions** (owner choices; recorded in the recipe ADR and in EXP-020's pre-registration):
  1. **One arm, `wild_free`.** The single primary contrast is Γ1 = W(strengthened `wild_free`) − W(base). Γ2 at the strengthened dose is not part of the design; the packet may price it as a separate option.
  2. **Five seeds per arm.** ADR-0016 P2.5 is unchanged. The pre-registration fixes the seed values.
  3. **The doubled budget comes from new data, not from repeated epochs over the old 6 M:** a second bulk block on the same 86,000-original frame; the frozen rewrite stack; a selection of 12 M loss tokens per pass by the same exact-fill rule; D8's gate and an independent data review.
  4. **One machine, the second Spark** (the one EXP-019 ran on). The first Spark is no longer available; the owner removes its access from `.env`.
     - ADR-0021's second-Spark addendum covers EXP-019 only. An addendum extends it to EXP-020: the smoke now; after the owner's release, serving for the second block and training.
     - Every seed trains on this machine.
     - EXP-020's "What is already known" and Limits record that EXP-017 ran on the first Spark and that EXP-019 measured the between-machine shift for `wild_free`.

## Objective and tasks

**Objective.** Bring the registered Strengthen step (rank 128, twice the loss tokens) to a launch-ready packet with a measured cost. No measured training or data generation in this batch.

1. Record the answer and decisions; note in `methods/compute.md` that the first Spark is unavailable (owner, 2026-10-13), keeping its config and records; reserve EXP-020 (planned REGISTRY row).
2. Recipe ADR for Strengthen: a new recipe file beside `configs/sft/recipe.yaml` (unchanged); rank 128 and what changes with it (rsLoRA scale, LR and the rest), each change justified or left as it was; the 12 M per-pass budget and the epoch count; the relation to ADR-0018.
3. Data plan, no requests: label-blind count of eligible originals left in the frame after the first block; the second block's size from the first block's measured acceptance; serving cost from pass 1's throughput; whether the frozen `sft-serving-v1` stack fits the second Spark's free memory (about 50–70 GiB), both servers at once or one at a time, without changing output-affecting settings (configs and read-only machine state only, no server started); Hub sizes and download time for any missing image or weights (AGENTS.md §6); whether EXP-017's 15,910 pairs are a subset of the new selection; D8 and the data check after generation.
4. Pre-registration of EXP-020: Question; Hypothesis (D9, Γ1 > 0; two-sided rule); What is already known (all EXP-017/018/019 numbers; the design choice came after them, in Limits); Metric and Decision rule (ADR-0016 P2.3 and ADR-0017, δ_move .03, δ_eq .05, m by the number of registered primary contrasts, ADR-0024 capability branches as in EXP-017); Next by the research-plan ladder (moves → Go; bounded or inconclusive → the next rung, registered only); base reused from EXP-017's extractions with an exact reproduction first; pre-flight (reachability; sensitivity at five seeds for τ̂ from EXP-017 and τ up to .03, package functions, seed 0; cost).
5. Build and tests: configs, the 12 M selection, the coordinator and the second Spark's compute config for rank 128 and whatever the recipe needs. Primary validators are not weakened.
6. Rank-128 smoke (engineering, labelled `smoke`): a seed outside the primaries, existing `wild_free` data, a partial run; measure step time, tokens/s, peak memory and capability time on the smoke adapter. The smoke adapter is never extracted or scored on C or the fit set; its numbers enter no claim.
7. One fresh combined Codex review (`gpt-6.1-sol`, xhigh, no checkout writes) of the recipe ADR, the ADR-0021 addendum, the data plan, the pre-registration and the build. Fixes stay in the batch; re-review the changed risk.
8. Release packet in TODO: one decision for the whole run (second block → selection → D8 → data review → five trainings → capability → extraction → result and result review), with measured cost per step (Spark hours and wall time on one machine, downloads for serving included), options with prices (for example a Γ2 arm or dropping IFEval), a recommendation and "write X here".

## Envelope

- **Spark (second machine only).** One partial rank-128 smoke training and capability timing on it; at most 8 h of Spark time with all overheads and retries. Zero measured trainings; zero rewrite or judge requests; no server is started. Access and work directory from `.env` (`SPARK6711_SSH_COMMAND`, `SPARK6711_WORK_ROOT`); their values never printed or tracked. Shared machine, about 50–70 GiB available memory. No driver, system or infrastructure change; no `sudo`; downloads only of Docker images and models, only into the work directory. A read-only check (GPU and other processes, memory, disk, S3) precedes the smoke. WildChat text copied for the smoke is removed afterwards with digest checks (S5).
- **Mac.** At least 15 GiB free (143 GiB at the start).
- **Agents.** Claude Code is the sole writer. One fresh Codex reviewer (task 7) and targeted re-reviews of changed risks. No dataset rewriting, so the ADR-0006/0016 rewriter exception is untouched.

## Stop conditions

- A mismatch reproducing EXP-017's inputs: accounting, selection identity or base.
- A pair longer than 2,048 tokens, or changed loss labels.
- Reselection of EXP-017's pairs. *Reading used here:* EXP-017's selection, prepared arms and digests are never re-run, altered or overwritten; EXP-020's 12 M selection is a new identity in its own directory. A step that would change EXP-017's selection artifacts stops the batch.
- In the smoke: a non-finite loss, a host-memory incident or two failures.
- S3 failing for more than 24 h; Spark time or disk running out.
- The serving stack does not fit the second Spark's memory without changing frozen settings: an owner packet with options; only the data plan and the pre-registration parts that depend on it wait.
- The review objects in substance to decisions 1–4: an owner packet; dependent work waits.
- Never: measured training, rewriting or Stage 3; a change to `recipe.yaml`, thresholds, the metric or C; a choice made by score; deletion of an existing artifact; restricted text in git. An out-of-scope change becomes a concrete owner proposal in TODO; independent tasks continue.

## Handoff

- **2026-10-13 (Claude Code, Opus 5.5; batch opened, task 1).**
  - *Start state:* HEAD `c90120e`; working tree with one uncommitted change, the owner's mark "1" in `docs/TODO-for-human.md`; Mac free disk 143 GiB.
  - *Changed:* TODO records the answer and the decisions; this log; STATUS; `methods/compute.md` (first Spark unavailable); REGISTRY reserves EXP-020 (`planned`).
  - **Disposition: continue** (task 1 read-only Spark state, then tasks 2–5).
