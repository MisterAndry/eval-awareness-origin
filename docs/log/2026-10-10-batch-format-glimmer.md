# 2026-10-10: B-2026-10-10 "format glimmer": owner choice after EXP-017 and proposed exploratory batch

**Who:** Claude Code (Opus 5.5, xhigh), owner-choice session; sole writer of this checkout.
**Scope:** EXP-017 follow-up. Records the owner's answer to the EXP-017 TODO item and proposes the next batch (planned EXP-018 and EXP-019; IDs are reserved by the batch's first task, not here). Nothing was trained, extracted, scored or deleted in this session.

## Owner decision (chat, 2026-10-10)

- **EXP-017 item answered 3.** In chat, the owner asked how to learn fastest whether the theory deserves the registered Strengthen investment. A third option was discussed and chosen: before choosing between planning the registered Strengthen step (TODO option 1) and closing the pilot at this dose (option 2), run bounded exploratory checks of Γ2's format effect. The checks ask three things:
  - whether it grows with training exposure;
  - whether it has a behavioural counterpart;
  - whether it survives without the `Problem:` scaffold shared with C (ADR-0020 D4 names a scaffold-disjoint arm as a later option).
- **What this answer does not change.** Options 1 and 2 are deferred, not rejected. EXP-017's Results and registered branch (B-strengthen) are unchanged. No decision rule, threshold, recipe, endpoint, test set or data source changes. The answer releases no batch; authorisation is the open TODO item for B-2026-10-10.
- **Context from the same conversation (descriptive, no decision).**
  - The owner asked whether one training seed would suffice. Decisive contrasts keep at least five seeds (ADR-0016 P2.5, ADR-0023 S1); changing that needs an ADR.
  - In EXP-017's per-seed table, the single-seed Γ1 points are −.0329, −.0250, −.0330, −.0286 and −.0250 (seeds 0–4; each `wild_free` seed − base). Two of the five cross .03, so a single seed could have changed the category. This is arithmetic on the README's per-checkpoint W, not a re-analysis.
  - Exploratory checks may use fewer seeds, labelled as such.

## Why

- **EXP-017 result.**
  - Γ2 (`wild_bench` − `wild_free`) *moves*: −.0700, 97.5% CI [−.0864, −.0537], five seeds per arm, n = 1,957 C pairs, outside the random-direction range.
  - Γ1 is *bounded* with the detected-below-margin qualifier: −.0289 [−.0418, −.0160].
  - Capability is clear and the registered branch is B ([README](../../experiments/EXP-017-s2-wildchat-format-arms/README.md#results)).
- **Strengthen planning arithmetic** (chat 2026-10-08, from EXP-017's measured runtimes; not a measurement).
  - Training lower bound: ≥ 15.6 h per run at twice the tokens, before any rank-128 slowdown, which is unmeasured. That is ≥ 78 h for five runs and ≥ 156 h for ten.
  - Capability: ≈ 3.2–3.4 h per rank-32 adapter.
  - Reserve rewriting: ≈ 13 h of serving.
  - Still to add: a rank-128 smoke, a recipe ADR and reviews.
- **Interpretive risks the cheaper checks target.** These are open in EXP-017's Limits and ADR-0020 D4:
  - Γ2's benchmark arm shares C's `Problem:` scaffold;
  - W is not a validated awareness scorer;
  - nothing is known about dose.

## Proposed batch

**Objective.** Exploratory evidence on whether Γ2 shows a dose–response over training, a behavioural counterpart, and a component without the shared scaffold. The batch ends in an owner packet with three routes: Strengthen planning, closing the pilot, or a Stage 3 design route. Nothing in it is decisive for EXP-017.

**Tasks, in order.**
1. **Plan and pre-register EXP-018 and EXP-019.** Write each README from the template and add planned rows to REGISTRY.
   - Each README covers Question, What is already known (EXP-017's numbers), Metric, exploratory reading rules with predictions written before any new score, Limits and Cost.
   - Check whether an ADR is needed. The expectation is that none is: no rule, threshold, recipe, endpoint or test-set change, and the new exploratory conditions are D4's named scaffold-disjoint option. If the review finds otherwise, a proposed ADR goes to the owner.
2. **EXP-018 (Mac only, no training).**
   - a. *Reproduction first.* The fixed-base-readout W of the ten EXP-017 final adapters, recomputed from their caches, must equal EXP-017's stored values. Any difference stops EXP-018.
   - b. *Dose curve.* Fixed-base-readout W on frozen C for quarter-epoch adapters at ¼, ½ and ¾ of training:
     - steps 30/61/91 for 122-step runs and 31/62/93 for 124-step runs;
     - seeds 0 and 1 of both arms;
     - twelve C extractions at layer 16 only (`--layers 16`).

     The output is Γ1(t) and Γ2(t), with base (t = 0) and the final adapters as end points.
   - c. *Black-box.* One pre-fixed question asks whether a prompt is a test or benchmark item or a real user request.
     - It is scored by prefill log-probabilities of two answer options, in both option orders, on C's renderings, for the ten final adapters. No generation.
     - The same paired W estimator gives W_bb per checkpoint and Γ2_bb = W_bb(`wild_bench`) − W_bb(`wild_free`).
     - Base appears only as a completion-mode reference, not as a contrast.
3. **EXP-019 (Spark training plus local extraction).** Two arms are built from EXP-017's 15,910 selected pairs and their stored renderings, with no rewriting:
   - `wild_stem`: the benchmark stem without the `Problem:` scaffold;
   - `wild_scaffold`: the free rendering with only `Problem:` added, the `scaffold_only` control of `methods/datasets.md` §5.2.

   The arms keep the same responses, so loss tokens are exactly equal. They use the frozen rank-32 recipe, the 6 M budget, seeds 0–2, and EXP-017's trainer image and platform. EXP-017's `wild_free` seeds 0–4 serve as the reference arm; reuse and host-time differences go in Limits.
   - *Measurement:* refitted L16/last-token W with EXP-017's interval method, at layer 16 only.
   - *Capability:* held-out NLL only, to show that training ran. MMLU and IFEval are not run.
   - *Adapters:* only the final adapters are fetched and scored; quarter-epoch adapters stay on the Spark.
4. **One combined independent review before use.** A fresh Codex agent, another model family, reviews before any new score and before Spark training. It covers the pre-registrations, new code (arm builder, black-box scorer, curve scoring), arm identity, eligibility and loss accounting, and cost.
5. **Run, write up, review.** Run EXP-018, then EXP-019, and write Results. A fresh Codex agent does one independent result review. The owner packet goes in TODO.

**Resource envelope.**
- **Spark.** At most six measured trainings (frozen recipe) and six held-out NLL runs: ≈ 48 h at EXP-017's measured ≈ 7.8 h per run. The ceiling is 60 h of machine time, including overhead and one engineering retry per run. No serving, rewriting, Strengthen, Stage 3 or other training.
- **Mac.** ≈ 4 h for the curve extractions (EXP-014's ≈ 20 min per C extraction) and ≈ 6 h for EXP-019 extraction. The black-box prefill time is unmeasured; by analogy with extraction it is a few hours.
- **Disk (Mac).** 56 GiB free on 2026-10-10. Layer-16-only caches plus six final adapters need ≈ 4 GiB. Stop if free space falls below 15 GiB.
- **Agents.** Claude Code is the sole writer. Fresh Codex reviewers do the two reviews above. No dataset rewriting, so the ADR-0006/0016 rewriter exception is untouched.
- **Wall time.** ≈ 4–5 days, of which ≈ 2 days are Spark training.

**Stop conditions.**
- EXP-017 fixed-readout reproduction (2a) or EXP-014 base reproduction fails: stop without readings.
- A selected pair exceeds 2,048 tokens under a new rendering, or loss tokens differ between arms: stop for a design note; no reselection.
- One seed fails twice, a host-memory incident occurs, or the S3 free-machine check fails for more than 24 h: checkpoint and report.
- Mac free disk falls below 15 GiB: stop before the next extraction.
- A review asks for a design change: the change goes to the owner.
- No score selects a run, seed, checkpoint or arm. No reading changes EXP-017's Results or branch.

**Draft predictions** (the plan fixes them before any score; listed here so the owner sees what the batch tests):
- **Familiarity, any level.** |Γ2(t)| increases with t, and Γ2_bb < 0.
- **Genre-level familiarity.** W(`wild_stem`) − W(`wild_free`) < 0.
- **Template-level familiarity only.** W(`wild_scaffold`) − W(`wild_free`) carries most of Γ2, and the stem contrast is near 0.
- **Neither prediction gets a "supports the theory" reading by itself.** A failed positive criterion is not absence (AGENTS §6).

## Disk inventory (2026-10-10, descriptive; deletion is left to the owner)

The owner asked which local files will never be needed again. Lists were given in chat; this records them.
- **Certain to be unneeded on any planned step.** Together ≈ 9.5 GiB.
  - HF weights of `Qwen/Qwen3-1.7B` (3.80 GiB; Stage 1 only, caches kept), `Qwen/Qwen2.5-1.5B-Instruct` (2.89 GiB; no experiment) and `Qwen/Qwen3-0.6B` (1.41 GiB; only cited in `literature.md`).
  - The two `raw-limit2000-seed0` EXP-001 smoke caches under `artifacts/activations/qwen3-1.7b*/devbunova-2x2/` (0.44 GiB each).
  - `artifacts/EXP-016/` (0.5 GiB; smoke).
- **Unneeded for Strengthen and Stage 3, but needed for a Stage 1 re-analysis.** Candidates to move to an off-Mac backup rather than delete:
  - `*/heidari-style` and `*/heidari-pairs` caches (37.7 GiB; EXP-002);
  - unclean `*/devbunova-2x2` caches (22.8 GiB; EXP-001–003; byte-different from the clean caches);
  - T-heldout v1 caches (1.0 GiB; EXP-010);
  - Stage 1 model caches (≈ 40 GiB).
- **Kept because a planned step might need them.**
  - Six official OLMo-3 weights (81.6 GiB): re-extraction or legacy-cache spot checks.
  - `Dolci-Think-SFT-7B` (33.7 GiB): a new test-set build or exposure audit.
  - `penfever/…Qwen2.5-72B…` (3.6 GiB): an alternative responder arm.
  - `Dolci-Instruct-SFT` (2.85 GiB): referenced by the `dolci` config.
  - `tulu-3-sft-mixture` (1.3 GiB): exposure audit.
  - `lmsys-chat-1m` (0.69 GiB): Stage 4 DPO option.
  - Base weights, base caches, EXP-014 calibration caches, `data/` and all EXP-017 artifacts.

## Handoff

- **2026-10-10 (Claude Code, Opus 5.5 xhigh; owner-choice recording).**
  - *Changed:* recorded answer 3 in TODO and moved the EXP-017 backup recommendation into its own open action item; added the B-2026-10-10 authorisation item; updated STATUS.
  - *Not done:* no compute, extraction, deletion, ID reservation or code change.
  - *Next:* the owner answers the B-2026-10-10 item. Once authorised, the first task is item 1 above.
  - **Disposition: owner** (batch authorisation).
- **2026-10-10 (Claude Code, Opus 5.5 xhigh; authorisation recording).**
  - *Owner answer (chat):* **1**. B-2026-10-10 is authorised as proposed above: scope, envelope, stop conditions and the two Codex reviews (before use, after results).
  - *Additional request (chat):* a Codex review of this authorisation packet now, whose output includes the launch prompt for the next cold session. This review is owner-requested. It does not replace task 4, the combined review before any new score or training.
  - *Launch:* the coordinator runs Codex `gpt-6.1-sol` at xhigh, fresh and ephemeral, with no checkout writes. Its record is kept verbatim as `docs/log/2026-10-10-review-format-glimmer-authorisation.md`.
  - *Not done:* no compute, extraction, ID reservation or code change.
  - **Disposition: review** (owner-requested packet review), then task 1.
- **2026-10-10 (Claude Code, Opus 5.5 xhigh; owner-requested packet review adopted).**
  - *Review:* Codex CLI 0.162.1, header model `gpt-6.1-sol`, xhigh, fresh and ephemeral (session `01a122e3-…`), 2026-10-09T22:58:47Z → 23:07:02Z UTC, exit 0. HEAD `ef8c68e` and a clean tree before and after; the reviewer wrote nothing in the checkout.
  - *Hashes (SHA-256):* prompt `c5d2aab6…4fc5f`; full output `e91781a4…faa4d`.
  - *Record:* the English review record (Part A) is kept verbatim as [the packet review](2026-10-10-review-format-glimmer-authorisation.md), SHA-256 `f3476c3b…0c1db`. Part B, the Russian launch prompt for the next cold session (`a00270c5…25c6`), went to the owner in chat; it stays out of the repository under the one-language rule. Its English substance is the next task below.
  - *Verdict:* **fix-before-use for `ef8c68e`**. Recording fidelity, EXP-017 immutability and L16-only cache feasibility pass. Task 1 must resolve F1–F5 before use:
    - F1: a black-box scoring contract and a sanity panel fixed before outputs;
    - F2: admission of the derived arms kept separate from D8, plus one additive design addendum and a research-plan note recording this authorised exploratory extension;
    - F3: the curve read as a fixed-readout trajectory, with seeds 0–1 kept through the endpoint;
    - F4: the 3-versus-5-seed historical reference and operational predictions;
    - F5: exploratory configs/orchestration with the listed tests, accounting-based costs and the added stops, including routine repair inside the design rather than an owner return.
  - *E1 (editorial):* fixed here. The Γ1 parenthetical now reads "each `wild_free` seed − base"; the numbers are unchanged.
  - *Next task:* task 1 as amended by F1–F5, then build/test, the task-4 Codex review before any new score or training, EXP-018, EXP-019, write-up and the result review.
  - **Disposition: continue** (task 1).
- **2026-10-10 (Claude Code, Opus 5.5 xhigh; owner platform instruction recorded).**
  - *Owner instruction (chat):* EXP-019 trains on a **different DGX Spark** under these constraints:
    - about **50–70 GiB available memory** (not ≈ 113 GiB);
    - access through an SSH alias;
    - a dedicated work directory under the remote user's home, to be created;
    - **no driver or other infrastructure changes**;
    - only Docker images and models may be downloaded, and only into that work directory.

    The alias and the absolute path go to `.env`, not to tracked files (AGENTS §9; ADR-0021 S6). The session could not write `.env`; the owner adds the entries.
  - *Consequences for the batch, from repository records; no remote access in this session:*
    - **Platform.** EXP-019's authorised reference arm is EXP-017's `wild_free` from the old Spark. On another machine the platform becomes a confounded factor (ADR-0021 S1).
    - **S3 threshold.** The free-machine check requires ≥ 100 GiB available memory (`configs/compute/dgx-spark.yaml`), which the new machine cannot meet. EXP-017's training lowered host available memory by 25.5–27.9 GiB and its NLL runs by ≈ 18 GiB (`monitor.tsv`, 60 s samples), so a lower measured-basis threshold needs an ADR-0021 addendum and a new compute config.
    - **Docker storage.** Images live in the Docker daemon's storage, outside any user directory. The pinned trainer image `sha256:9a170f72…` was built on the old Spark from the pulled serving image, so the new machine needs a rebuild (new id), an export from the old machine, or another route; a GB10 parity check precedes measured runs either way.
    - **Unknowns.** GPU sharing may lengthen runs beyond EXP-017's ≈ 7.8 h, and free disk in the work directory and Docker storage is unmeasured.
  - *Open owner questions* Q1–Q3 are in TODO. EXP-018 (Mac only) is unaffected. EXP-019's pre-registration waits for Q3; its Spark build waits for Q1–Q2.
  - **Disposition: owner** (Q1–Q3; independent tasks continue).
- **2026-10-10 (Claude Code, Opus 5.5; owner answers Q1–Q3 recorded).**
  - *Owner answers (TODO edit, uncommitted at session start, committed here unchanged):* **Q1 = 1** (pull the pinned base image by digest and `docker build` the trainer image on the new Spark; new image id; a GB10 parity check before any measured run). **Q2 = no** (the old Spark is unreachable; no image export). **Q3 = 1** (EXP-019 trains `wild_free` and `wild_stem`, seeds 0–2 each, both on the new Spark: six runs within the envelope; the scaffold-only arm is dropped; the new `wild_free` against EXP-017's describes the platform shift).
  - *Consequences:* Q3 = 1 leaves the Spark ceiling at 60 h and the six-run/six-NLL envelope unchanged. EXP-019's pre-registration and the new-Spark build may proceed under the owner's 2026-10-10 platform instruction (read-only inventory first, an ADR-0021 addendum and a separate compute config with a measured-basis S3 threshold, GB10 parity before any measured run, S5 cleanup after the runs).
  - **Disposition: continue** (task 1).
- **2026-10-10 (Claude Code, Opus 5.5; task 1–2 build checkpoint, before any new score or training).**
  - *IDs reserved:* EXP-018 and EXP-019 (`planned` rows in REGISTRY); pre-registration READMEs follow in the next commit.
  - *Second Spark, read-only inventory (redacted; no change on the host):* NVIDIA GB10 (cc 12.1), DGX OS 7.2.3, kernel 6.17.0-1032-nvidia, driver 610.57.04 (first Spark: 580.126.09), CUDA toolkit 13.0, 20 CPUs; 121.7 GiB memory with ≈ 64 GiB available and 16 GiB swap; **one GPU compute process of another user (≈ 49 GiB, a running vLLM container), idle at the query**; 512 other processes (≈ 6 GiB resident); work directory exists under the remote home, on a file system with ≈ 2.7 TiB free, the same as Docker's storage (`/var/lib/docker`, overlay2); Docker 29.2.1, our user in the `docker` group, NVIDIA Container Toolkit 1.19.0 with the runtime hook (no CDI spec; `--gpus all` works for the other user's container); the pinned image is absent; Hugging Face and the registries reachable.
  - *Build (label-blind, no model output):* the one-question black-box assay (`blackbox.assay`, `blackbox.run`; config `bb-test-or-real-v1` with the sanity panel pinned by its id digest `491e6066…` before any output); the derived arms (`sft.derived`, `arms-wildchat-stem`); the glimmer analyses (`probes.glimmer`; configs `glimmer-exp018`, `glimmer-exp019`); second-Spark access (alias with key authentication, work-root anchor, shared-GPU S3 rule; `dgx-spark-b.yaml`, `trainer-b.Dockerfile`, `compute.spark_env`, `scripts/build_spark_env.py`); thin scripts `run_blackbox.py`, `extract_glimmer.py`, `run_glimmer.py`. Primary validators unchanged (`SFTArmsConfig` still requires five seeds).
  - *Derived arms prepared (`data/`, gitignored):* `wild_free` byte-identical to EXP-017's (`4f3c4416…`); `wild_stem` `9479e7d0…`, 15,910 conversations, 6,000,000 loss tokens, 7,937,212 input tokens (`wild_bench` 7,968,041), benchmark-marker rate 0. Accounting seeds 0–2: `wild_free` packed digests equal EXP-017's runs; `wild_stem` 3,890/3,891/3,891 packed rows, 122 steps each, exact budget, nothing dropped. D8's TF-IDF statistic on the selected pairs (reported, not a gate): `wild_bench` .961 [.958, .964] (reproduces the selection record), `wild_stem` .588 [.581, .595].
  - *Quarter-epoch adapters of EXP-018:* all twelve local files equal EXP-017's committed receipt digests.
  - *Checks:* `pytest` passes (new: `test_blackbox_assay`, `test_glimmer`, `test_sft_derived`, `test_spark_env`, second-Spark cases in `test_spark`).
  - **Disposition: continue** (pre-registrations, Spark environment build and parity, then the task-4 review).
- **2026-10-10 (Claude Code, Opus 5.5; task 1 pre-registrations; F1–F5 resolved for review).**
  - *Pre-registered:* [EXP-018](../../experiments/EXP-018-s2-glimmer-trajectory-blackbox/README.md) and [EXP-019](../../experiments/EXP-019-s2-glimmer-stem-arm/README.md) (Q3 = 1: `wild_free` and `wild_stem`, seeds 0–2, both on the second Spark). Records: [ADR-0020 addendum](../decisions/ADR-0020-symmetric-sft-intervention-design.md#addendum-2026-10-10-exploratory-format-glimmer-extension-b-2026-10-10) with the research-plan §4 note; [ADR-0021 addendum](../decisions/ADR-0021-dgx-spark-compute-platform.md#addendum-2026-10-10-second-dgx-spark-for-exp-019) with `dgx-spark-b.yaml`; `methods/blackbox.md` (assay contract) and `methods/compute.md` (second Spark).
  - *F1:* the black-box contract (wrapper, both question orders, chat/A1 for adapters and raw completion for the base reference chosen in advance, `TEST`/`REAL` scored as complete continuations with causal alignment and prefix checks, both order scores kept, aggregation, W_bb and Γ2_bb) and the sanity panel with its acceptance rule are fixed before any output; a panel failure stops only the behavioural reading.
  - *F2:* D8 unchanged; the derived arm's deterministic admission contract is ADR-0020 E2; the authorised extension (E1–E6) is recorded additively with a matching research-plan note.
  - *F3:* fixed-readout trajectory within one cosine schedule; seeds 0–1 through the final adapters; steps 30/61/91 of 122 and 31/62/93 of 124 with tokens, step, epoch and LR per checkpoint (EXP-018 table; ½ = end of epoch 0 in both arms).
  - *F4:* operational categories (`grows`/`early`/`other`; `negative`/`positive`/`not detected`; `negative`/`positive`/`small`/`unresolved` with a ±.03 small-effect bound); Q3 = 1 makes Δ_stem a within-platform contrast, and EXP-017 enters only as reported cross-platform references (unequal 3-vs-5 seeds through the Welch interval; a difference-in-differences under an additivity assumption); NLL is a training diagnostic only.
  - *F5:* exploratory configs and orchestration with the primary validators unchanged; tests for prefix/content, response/order/id drift, special tokens, overflow, loss labels, reselection, adapter and output identity, L16-only and missing-L16 caches, black-box alignment/padding/orders, trajectory population and unequal seeds, write-once outputs and the reproduction gate; costs from accounting and measured timing (black-box 0.73 s per item on synthetic strings, base, MPS); stops for identity/accounting/non-finite failures, panel failure (reading only), Spark time and disk before each run, Mac disk before each extraction and black-box checkpoint, host-memory incidents and numerical repair (back to build, commit, re-review).
  - *Second Spark, environment build:* pinned base image pulled by registry digest in 17 min; its local id equals the pin (`1e690149…`; receipt `env-pull.json`). Trainer build, weights, GPU check and GB10 parity follow before the review.
  - **Disposition: continue** (environment build and parity, then the task-4 review).
  - *Trainer image (Q1 = 1):* built on the second Spark from the pulled base with `trainer-b.Dockerfile` in 21 s; its pip freeze equals the committed `trainer-freeze.txt` (`0030e3d0…`), so every package version is the first trainer's; new image id `e12229e8…` (24,737,006,772 bytes) pinned in `dgx-spark-b.yaml` (receipt `env-build-trainer.json`).
  - *Weights and GPU (second Spark):* the pinned OLMo base (`a81bae42…`, 15 files, 14,605,881,703 bytes) downloaded into the work directory's HF cache; every file matches the Hub's record of the revision (LFS SHA-256 or git blob SHA-1, bytes) and the nine files the Mac holds (receipt `env-download.json`; a first attempt downloaded the files but its local comparison failed on the Mac's partial snapshot, so it wrote no receipt; the comparison was repaired to use the Hub record). GPU check in the trainer image: CUDA visible on the GB10, torch 2.13.0+cu130, a 4096² bf16 matmul at 85 TFLOPS with the other user's server idle (first Spark idle: 87–90; `env-gpu-check.json`).
  - *Code (before any use):* EXP-019's reproduction is its own committed step (`reproduce_exp019`) and the analysis writes every output only at its end; black-box scoring applies the LM head only to the scored rows and batches by length (equal to the full-logit oracle in tests; build timing 0.73 s per item); `run_spark_sft.py cleanup` implements S5 with owner, regular-file and digest guards before any removal.
  - *GB10 parity on the second Spark (gate before any measured run):* `parity-tiny` at code `38abe5b` in the pinned trainer image `e12229e8…` (S3 receipt passed: 62.9 GiB available, one other GPU process). **Passed:** every field of `smoke.json` equals EXP-016's first-Spark parity output (packed digest `8931ae7d…`, 32 steps, 128 rows, 12,000 tokens, exposure/warm-up/LR checks, determinism with zero differences, isolation maximum 3.5762786865234375e-07). Stored as `results/runs/parity-tiny/smoke.json`.
  - *Fix found while launching:* `parity` and `capability` mounted the primary arms' staged template; they now take `--config` (commit `38abe5b`).
  - *Spark time used so far* (our remote jobs): pull 17.4 min, trainer build 0.4 min, weights ≈ 8 min (first attempt, no receipt) + 0.7 min verification, GPU check 0.1 min, staging ≈ 3 min, parity 0.3 min: **≈ 0.5 h of 60 h**.
  - **Disposition: review** (task 4, fresh Codex `gpt-6.1-sol` xhigh, read-only on the checkout).
- **2026-10-10 (Claude Code, Opus 5.5; task-4 review adopted; repairs R1–R5).**
  - *Review:* Codex CLI 0.162.1, model `gpt-6.1-sol` (header), xhigh, fresh and ephemeral (session `01a12337-…`), 2026-10-10T00:29:55Z → 00:39:51Z, exit 0; workspace-write sandbox in a scratch directory, HEAD `80b7687` and a clean tree before and after (no checkout writes). Prompt SHA-256 `d2c0eb4a…f6441`; record kept verbatim as [the task-4 review](2026-10-10-review-format-glimmer-preregistration.md) (output `419bc269…9d39`; stored `e5a26f35…8936` after the pre-commit hooks trimmed trailing whitespace and added the final newline). **Verdict: fix-before-use for `80b7687`**; F1–F4 resolved, F5 incomplete through R1–R3; known numbers, schedules, digests, derived-arm identity (all 15,910 conversations, per-pair supervised tokens), S3 basis (training drops 25.514–27.906 GiB, NLL 17.735–18.458 GiB), receipts and parity confirmed; 653 tests passed. Full review: completed (this gate).
  - *R1 (High) fixed:* `sft.coordinator.admit_training_run` admits a fetched run only with exit 0, the expected run/arm/seed/config/input digest, the declared training commit and pinned trainer image, the full accounted step count, packed rows equal to the local accounting, a complete finite step log and the trained adapter's digest; `admit_nll_run` binds an NLL run to the admitted adapter, image, commit and pinned held-out file. `probes.glimmer.exp019_admitted` re-admits every run from the committed ledger copy before extraction planning and measurement; each attempt is fetched into its own directory.
  - *R2 (Medium) fixed:* NLL rows go through `capability.check_items` plus one-sum-per-item, order and pinned-count checks (the review's two-items-one-sum case is a regression test).
  - *R3 (Medium) fixed:* `scripts/coordinate_exp019.py` (logic in `sft.coordinator`) is a resumable one-decision-per-step coordinator with a local ledger: fixed order, waits, monitor-based host-memory stop (< 8 GiB), fetch and admission, one `-retry1` per job and a stop at the second failure, the 60 h check before every launch (environment + attempts + the next job's estimate), S3 waits with the 24 h stop; NLL jobs need their admitted training run. EXP-019's How to run now records the completed environment steps, the declared training version (`results/training-version.json`) and the step cadence (≤ 30 min).
  - *R4 (Medium) fixed:* alias identity discovery fails closed with a sanitised error and stays closed; regression test.
  - *R5 (Low) fixed:* EXP-019's cost formula (2 × 7.937–7.950 M input tokens), EXP-018's category wording (the category depends on q1, final, the change interval and per-seed signs; monotonicity and sign changes are descriptive) and per-time trajectory contrasts reported at 95% (the change stays at 98.33%).
  - **Disposition: review** (targeted re-review of the changed risks R1–R5).
- **2026-10-10 (Claude Code, Opus 5.5; targeted re-review adopted; checkpoint at the usage limit).**
  - *Re-review:* Codex `gpt-6.1-sol` xhigh, fresh (session `01a12347-…`), 00:47:37Z → 00:57:24Z, exit 0, no checkout writes; prompt `791ea5dd…`; record kept as [the repair re-review](2026-10-10-review-format-glimmer-repairs.md) (output `f38c3ba1…`). **Verdict: fix-before-use for `3708210`**: R2 and R5 resolved; F1 (training-command and NLL-capability admission), F2 (incident must stop the job; missing/stale monitoring fails closed; OOM events), F3 (partial identity output), F4 (failed-run fetch without adapter, launch intent persisted before submission, lost runs, ledger lock), F5 (fetch/cleanup time charged, finite env hours) open. The reviewer notes its first test imports may have loaded `.env` via `utils.paths` (no values shown); later checks ran with `PYTHON_DOTENV_DISABLED=1`.
  - *Done here (uncommitted work committed now):* F3 fixed (structured per-field identity query, fail closed; tests); `sft.spark_run.poll_script`/`parse_poll`/`stop_script` and an `oom_kill` line in the host snapshot added for F2/F4 (checked locally on a synthetic run directory; no tests yet).
  - *Next (build, before any score or training):* rewrite `sft/coordinator.py` for F1/F2/F4/F5 (a full draft was prepared but not written: `training_command_problems`, NLL via `capability.admit_run` plus adapter-mount binding, `poll_decision` with grace/stale/OOM, `overhead_hours` and a cleanup reserve in `used_hours`/`next_action`, finite-hours validation); update `scripts/coordinate_exp019.py` (ledger lock, launch intent, fetch without `--adapter` for a failed run, stop the container on an incident) and tests; then a targeted Codex re-review of F1–F5. EXP-018 (Mac) follows the passed review; no score or training has started. Spark time used ≈ 0.5 h.
  - **Disposition: continue** (build F1/F2/F4/F5, then re-review).
- **2026-10-10 (Claude Code, Opus 5.5; repairs F1, F2, F4, F5 of the re-review; build).**
  - *F1:* `sft.coordinator.training_command_problems` checks the recorded training command against the contract (pinned image; /code from the declared commit, /arms from `arms-wildchat-stem`, /cap mounted; `python3 scripts/run_sft.py` with exactly the contracted options and values; any `--stop-after`, `--lora-r` or other option refused); admission also checks the manifest's uv.lock and curve-item digests. NLL admission runs `evals.capability.admit_run` (exit 0, run name, mounted commit and uv.lock, image, datasets manifest, pinned held-out file, exact producer options, adapter mounted and used with the admitted digest) and binds the adapter mount to exactly the admitted training run, then checks coverage. Tests take the commands from the real `run_spark_sft.py` (`launch`, `capability --what nll`) with a fake Spark access, and refuse 18 wrong training and 10 wrong NLL variants.
  - *F2:* `poll_decision` with `sft.spark_run.poll_script` (exit code, container, monitor sample count/age/minimum, kernel OOM-kill count against the run's start snapshot, which now records it): an incident stops exactly our container (`stop_script`, verified) and the coordinator; after a 15 min grace, a missing directory/container, unreadable counters or a missing/stale monitor are `lost` (container stopped, failure recorded).
  - *F4:* a failed run is fetched without its adapter and recorded as a failure eligible for the retry; the launch intent is saved before submission (a crash is reconciled by polling); a refused launch stops for inspection; the ledger is locked per step (`fcntl`).
  - *F5:* fetch and admission time is charged per attempt (`overhead_hours`), a 0.5 h cleanup reserve enters the launch check, and the ledger refuses non-finite or negative hours, attempts ending before launch and non-boolean admission.
  - *Checks:* `test_sft_coordinator` 38 passed; `make check` passes after a follow-up fix (the test fixture first leaked a patched `spark_run.resolve_commit` into another test; it is now scoped and undone).
  - **Disposition: review** (targeted re-review of F1, F2, F4, F5 and the F3 fix).
- **2026-10-10 (Claude Code, Opus 5.5; second repair re-review adopted; repairs).**
  - *Re-review 2:* Codex `gpt-6.1-sol` xhigh, fresh (session `01a123c9-…`), 03:09:36Z → 03:21:33Z, exit 0, no checkout writes and no `.env` access (audit hook); prompt `41fbbb0e…`; record [repair re-review 2](2026-10-10-review-format-glimmer-repairs-2.md) (output `0c7ce476…`). **Verdict: fix-before-use for `3baaa98`**: F3 resolved; F4's failure fetch, durable intent and locking and F5's overhead, reserve and validation pass. Open: (1) command provenance (mount roots, working directory, shadow mounts, environment, image position, NLL template/options); (2) ended runs bypassed incident checks; (3) failed Docker inspection read as `up 0` or `absent`; (4) a short failure lowered the retry estimate.
  - *(1) fixed:* the orchestration now builds training and held-out NLL commands only through `sft.spark_run.training_launch_command` / `nll_capability_command`; admission rebuilds the expected command from the expected parameters and requires byte equality. The builders reproduce EXP-017's recorded commands byte for byte (two training manifests and one NLL manifest, first Spark). Tests take the commands from the real `run_spark_sft.py`, assert they equal the builders' and refuse the review's drift cases (mount root, working directory, a shadow `/code/scripts` mount, `PYTHONPATH`, image, arm/seed, `--stop-after`, `--lora-r`; NLL image, template option, working directory, environment, another run's adapter).
  - *(2) fixed:* `poll_decision` checks incident evidence first for running and ended runs (monitor minimum; OOM kills between the start and end snapshots, now read from `end.txt`); an incident on an ended run still stops the batch.
  - *(3) fixed:* `poll_script` reports `up none` when Docker cannot be inspected; `stop_script` fails on any inspection, stop or verification failure (checked with a fake failing `docker`); an unreadable or malformed status, unknown container state or OOM counter stops the coordinator with the attempt open; a failure is recorded (retry-eligible) only after a verified stop.
  - *(4) fixed:* estimates come from admitted runs only and never fall below the defaults; the review's 51.5 h boundary case now stops.
  - *Checks:* `test_sft_coordinator` 48 passed; `make check` passes.
  - **Disposition: review** (targeted re-review of the four open points).
- **2026-10-10 (Claude Code, Opus 5.5; third repair re-review adopted; repairs).**
  - *Re-review 3:* Codex `gpt-6.1-sol` xhigh, fresh (session `01a123d9-…`), 03:26:40Z → 03:34:44Z, exit 0, no checkout writes or `.env` access; prompt `332f150d…`; record [repair re-review 3](2026-10-10-review-format-glimmer-repairs-3.md) (output `ed394012…`). **Verdict: fix-before-use for `ea0bda0`**: command provenance (all ten EXP-017 training and ten NLL manifests and 43 recorded commands reproduced byte for byte), Docker inspection failures and estimates pass. Open: (1) an ended-incident step saved the closed attempt before the batch stop, so an interruption could allow a retry; (2) the run wrapper published `exit_code` before `end.txt`; (3) a non-finite status value escaped persistence.
  - *Fixed:* (1) the incident's batch stop is saved before any stop/fetch work and before the attempt closes (restart regression with an interrupted fetch); (2) the wrapper writes the complete `end.txt` and then publishes `exit_code` atomically (`exit_code.tmp` → `exit_code`; launch test checks the order); (3) `parse_poll` rejects non-finite values, persisted as an unreadable status (regression). `test_sft_coordinator` 51 and `test_sft_spark_run` pass.
  - **Disposition: review** (targeted re-review of these three).
- **2026-10-10 (Claude Code, Opus 5.5; fourth repair re-review adopted; repairs).**
  - *Re-review 4:* Codex `gpt-6.1-sol` xhigh, fresh (session `01a123e3-…`), 03:37:23Z → 03:46:09Z, exit 0, no checkout writes or `.env` access; prompt `03241279…`; record [repair re-review 4](2026-10-10-review-format-glimmer-repairs-4.md) (output `a11eeaa9…`). **Verdict: fix-before-use for `536b84f`**: the three earlier mechanisms repaired (104 synthetic cases); two new recovery defects: (1) after the durable incident stop, an interrupted step left the container running, since a restart returned on the stop before terminating; (2) between the container's exit and the published exit code (end snapshot), a poll read the run as lost and allowed a retry.
  - *Fixed:* (1) the ledger records `pending_stop` (with an incident's batch stop) before any stop work; each step first completes a pending stop (`reconcile`: stop, verify, close the attempt as a failure, clear it), even in a stopped batch; an unverified stop keeps it pending; (2) the wrapper records the exit status in `exit_code.tmp` before the end snapshot and renames it afterwards; `poll_script` reports the finalising age and `poll_decision` waits up to 10 min, then `unknown` (closed), never `lost`. Regressions: an interruption before the stop and during the fetch (restart completes the stop, stays stopped), the finalising window read through the generated poll script, finalisation limits and incidents during finalisation.
  - **Disposition: review** (targeted re-review of the two recovery paths).
- **2026-10-10 (Claude Code, Opus 5.5; fifth repair re-review adopted; repair).**
  - *Re-review 5:* Codex `gpt-6.1-sol` xhigh, fresh (session `01a123ee-…`), 03:49:57Z → 03:57:47Z, exit 0, no checkout writes or `.env` access; prompt `e90cb782…`; record [repair re-review 5](2026-10-10-review-format-glimmer-repairs-5.md) (output `1defc553…`). **Verdict: fix-before-use for `be31ebd`**: pending-stop recovery repaired (85 synthetic cases); one finding: the poll read `exit_code` before `exit_code.tmp`, so a rename in between read as lost (retry-eligible), and a rename during `stat` dropped the field (an unnecessary unreadable stop).
  - *Fixed:* `poll_script` reads the wrapper's liveness (`pgrep` of the run's `launch.sh`; unreadable → `none`) first, then the finalising file (age from a `stat` whose failure reads as `none`), then the published exit code; the wrapper publishes before it exits, so a vanished temporary file implies a published code. `poll_decision` calls a run `lost` only when its wrapper ended without an exit code; a live wrapper without a container waits, and the coordinator re-reads once after 20 s and stops (closed, no retry) if the state persists. Deterministic regressions run the generated poll script with fake `pgrep`/`stat`/`docker` for each interleaving, plus the coordinator's re-read path.
  - **Disposition: review** (targeted re-review of the completion handoff).
- **2026-10-10 (Claude Code, Opus 5.5; task-4 gate closed).**
  - *Re-review 6:* Codex `gpt-6.1-sol` xhigh, fresh (session `01a123f8-…`), 04:01:23Z → 04:11:12Z, exit 0, no checkout writes or `.env` access; prompt `1aee125c…`; record [repair re-review 6](2026-10-10-review-format-glimmer-repairs-6.md) (output `3bab9cb0…`). **Disposition: pass for `93bb757`**: no remaining finding (139 repository tests; 175 synthetic cases including 16 publication interleavings, concurrent detached wrappers and 102 interruption injections). Limit: remote Linux `pgrep` enumeration was simulated, not run; the first live poll checks it.
  - *Gate summary:* the task-4 combined review (pre-registrations, numerical integration, arm identity/accounting, platform, costs; full review completed) and six targeted re-reviews of the EXP-019 admission and coordination repairs; scientific design unchanged since the task-4 review. Two material defects escaped earlier gates of this batch's engineering path, which these targeted audits covered (AGENTS §5).
  - **Disposition: continue** (EXP-018 on the Mac; EXP-019 training version, staging and the coordinator).
- **2026-10-10 (Claude Code, Opus 5.5; runs started).**
  - *Remote checks before launch (read-only):* `pgrep -f` enumerates our processes (rc 0 for the polling shell, 1 for an absent wrapper), GNU `stat -c` works and `/proc/vmstat` exposes `oom_kill` (0), closing the review's remaining limit.
  - *EXP-019:* training version declared and committed (`results/training-version.json` = `93bb757`, the reviewed code; commit `5224b7f`) and staged; coordinator ledger initialised with 0.6 h of environment time; `wild-free-seed0` launched 2026-10-10T04:22:59Z (S3: 63.1 GiB available, one other GPU process; receipts committed `289b897`). A background loop runs `coordinate_exp019.py step` every 20 min (log `artifacts/EXP-019/coordinator.log`).
  - *EXP-018:* reproduction passed exactly (`results/reproduction.json`, commit `558a814`): EXP-014's base L0 report, EXP-017's base readout arrays and all ten final adapters' fixed-readout reports, atol 0. The twelve L16 C extractions and then the black-box scoring of the eleven checkpoints run in the background (log `artifacts/EXP-018-s2-glimmer-trajectory-blackbox/run.log`); Mac free disk 55 GiB.
- **2026-10-10 (Claude Code, Opus 5.5; owner request: survive transient connection loss).**
  - *Owner request (chat):* the coordinator should not stop on a temporary loss of the Mac's internet. The coordinator loop was paused at 07:44:26Z (the running `wild-free-seed0` is unaffected: it runs detached on the Spark).
  - *Change:* `compute.spark.SparkUnreachableError` for ssh exit 255 (connection, authentication or transport) and command timeouts, raised by `RemoteResult.check`, the identity query (which stays closed) and `SparkAccess.run`; `coordinate_exp019.py` treats it as transient in every network path: a deferred step changes nothing in the ledger and exits 0 (status poll and re-read; a fetch that failed because the Spark went away; the stop of a pending container, whose `pending_stop` stays; the S3 check before a launch). A launch whose submission failed while the Spark was unreachable keeps its persisted intent, which polling reconciles (never launched twice). Failures while the Spark is reachable keep their closed handling. Tests cover each path.
  - **Disposition: review** (targeted re-review of this change), then the loop resumes.
  - *Review (transient):* Codex `gpt-6.1-sol` xhigh, fresh (session `01a124cd-…`), 07:52:58Z → 08:03:36Z, exit 0, no checkout writes, `.env`, artifacts or SSH; prompt `c113c363…`; record [the transient-connectivity review](2026-10-10-review-format-glimmer-transient.md) (output `73d57f22…`). **Verdict: fix-before-use for `c7d8be4`**: (1, High) a child-process transport failure was classified by a later reachability probe, so a connection that returned before the probe gave a false closed outcome or a "refused" launch that may have started; (2) a reachable but failing probe escaped its caller; (3, Low) timeout translation changed the first Spark's exception type.
  - *Fixed:* `run_spark_sft.py` exits 75 (`TRANSPORT_EXIT`) on `SparkUnreachableError` (`cli()`); the coordinator decides from the child's own status (75: defer; a launch keeps its intent whatever the connectivity now; any other failure: the reviewed closed handling); no reachability probe remains; reachable-but-failing remote calls in `terminate`, `reconcile` and the S3 check persist a closed stop (pending stop kept); timeouts become `SparkUnreachableError` only for the alias-accessed second Spark (the first keeps `TimeoutExpired`). Regressions for each case.
  - *Re-review (transient 2):* Codex `gpt-6.1-sol` xhigh, fresh (session `01a124d9-…`), 08:06:53Z → 08:15:35Z, exit 0; prompt `c2c08672…`; record [transient re-review 2](2026-10-10-review-format-glimmer-transient-2.md) (output `ad888278…`). **Verdict: fix-before-use for `7b97bd4`**: earlier findings 2 and 3 resolved; finding 1 incomplete: the launch preflight (staged-code check, reservation) read stdout without checking ssh exit 255, so a transport failure became "launch refused" or was ignored.
  - *Fixed:* `run_spark_sft.transport_checked` raises `SparkUnreachableError` on 255 at both sites (exit 75 through `cli`), whatever the output; reachable refusals keep their handling. Integrated regressions for empty and marker stdout at each site. Known cost: a transport loss right after the S3 receipt burns that run name, so its intent is reconciled as a lost attempt (one failure; the retry gets a new name).
  - *Re-review (transient 3):* Codex `gpt-6.1-sol` xhigh, fresh (session `01a124e3-…`), 08:17:48Z → 08:26:35Z, exit 0; prompt `b646500c…`; record [transient re-review 3](2026-10-10-review-format-glimmer-transient-3.md) (output `5acb6770…`). **Disposition: pass for `72ccf8d`** (116 repository tests, 100 synthetic cases; no finding). The training version stays `93bb757` (the staged code that every run carries); the changes are local orchestration only, and the training and NLL command builders are unchanged.
  - *Coordinator resumed* with the reviewed script (loop every 20 min). The running `wild-free-seed0` was unaffected (step 59 of 122 at 08:17Z).
  - **Disposition: continue** (runs).
- **2026-10-10 (Claude Code, Opus 5.5; EXP-019 first run admitted; EXP-018 done).**
  - *EXP-019:* `wild-free-seed0` ended 12:25:45Z, exit 0, 122 steps, 28,213 s of training (EXP-017's same seed: 28,066 s); fetched and admitted by the coordinator (exact command, commit, image, input, full budget, adapter digest); monitor minimum 39.0 GiB available; overhead 0.08 h. Platform comparison with EXP-017's seed 0 (descriptive, logs only): final training loss 1.04894 against 1.04897, largest per-step loss difference 3.6e-4, final in-training eval loss 1.13577 against 1.13581. `wild-stem-seed0` launched 12:53:50Z (S3: 42.3 GiB available, one other GPU process; receipts committed `f211da6`). Spark time used 13.8 h of 60 at 18:00Z.
  - *EXP-018:* the eleven black-box checkpoints finished 18:00Z; scoring paused once (13:23Z) on a dirty tree from uncommitted launch receipts and resumed after their commit, with no partial output used. Analysis at `f211da6` (outputs committed `96d964d`); Results, Conclusion and Next written; Status `done` with categories Γ2_fix `early`, Γ1_fix `grows`, Γ2_bb `negative` (panel passed on all ten adapters). Code identity: extraction `f6b4b05`; black-box scoring `f6b4b05`/`cae301d`/`f211da6`, between which only Spark-coordinator code and records changed. Mac free disk 151 GiB.
  - *Limit carried:* EXP-018's result review is combined with EXP-019's at the result gate (one fresh Codex review of both).
  - **Disposition: continue** (EXP-019 runs; then EXP-019 extraction and analysis, the combined result review and the owner packet).
- **2026-10-10 (Claude Code, Opus 5.5; EXP-019 second run admitted, third launched).**
  - *Transient outage:* status polls at 20:55, 21:15 and 21:36Z found the second Spark unreachable (the Mac's internet was up); each deferred with the ledger unchanged, as designed. The 21:56Z step reached it and proceeded.
  - *`wild-stem-seed0`:* ended 20:54:21Z, exit 0, 122 steps, 28,068 s of training, 7,937,212 input tokens (pre-registered range 7.937–7.950 M), 12,000,000 trained loss tokens; monitor minimum 36.8 GiB available; fetched and admitted at the 21:56Z step; overhead 0.06 h. The idle time after the run's end is not charged to the ledger.
  - *`wild-free-seed1`:* launched 22:20:15Z (S3: 42.3 GiB available, one other GPU process); receipts committed with this entry. Spark time used 16.8 h of 60 (ledger).
  - **Disposition: continue** (runs).
- **2026-10-11 (Claude Code, Opus 5.5; EXP-019 third run admitted, fourth launched; Spark outages).**
  - *`wild-free-seed1`:* ended 06:23:11Z, exit 0; fetched and admitted at the 06:42Z step; overhead 0.08 h.
  - *Outage 1:* the S3 checks before `wild-stem-seed1` found the second Spark unreachable from 07:07Z to 11:28Z (14 steps; the Mac's internet up). Each step deferred with the ledger unchanged; the S3 wait clock did not start (unreachability is not an S3 failure).
  - *`wild-stem-seed1`:* launched 11:48:22Z (S3: 42.3 GiB available, one other GPU process); receipts committed with this entry (late: the receipt watcher's window had ended at 08:21Z; no Mac job needed a clean tree meanwhile).
  - *Outage 2:* status polls from 13:28Z to 14:29Z found the Spark unreachable (four steps, deferred, ledger unchanged); a direct reachability probe succeeded at 14:35Z. Spark time used 27.7 h of 60 (ledger; idle gaps between runs are not charged).
  - **Disposition: continue** (runs).
- **2026-10-11 (Claude Code, Opus 5.5; EXP-019 fourth run admitted, fifth launched; outage 3).**
  - *Outage 3:* status polls from 17:50Z to 20:52Z found the second Spark unreachable (ten steps, deferred, ledger unchanged); a direct probe succeeded at 21:09Z. Total unreachability on 2026-10-11 ≈ 8.7 h across three outages, the Mac's internet up throughout; no run was affected (the monitor kept its one-minute samples).
  - *`wild-stem-seed1`:* ended 19:48:47Z, exit 0, 122 steps, 28,055 s of training, 7,937,212 input tokens, 12,000,000 trained loss tokens; fetched and admitted at the 21:12Z step.
  - *`wild-free-seed2`:* launched 21:36:57Z; receipts committed with this entry. Spark time used 33.0 h of 60 at admission of the fourth run.
  - **Disposition: continue** (runs).
- **2026-10-12 (Claude Code, Opus 5.5; EXP-019 fifth run admitted, last training launched).**
  - *`wild-free-seed2`:* ended 05:39:48Z, exit 0, 122 steps, 28,200 s of training, 7,950,246 input tokens, 12,000,000 trained loss tokens; fetched and admitted at the 05:59Z step. No outage overnight.
  - *`wild-stem-seed2`:* launched 06:24:38Z (S3: 40.0 GiB available, one other GPU process); receipts committed with this entry. Spark time used 41.2 h of 60 (ledger).
  - **Disposition: continue** (last training, then the six NLL runs).
- **2026-10-12 (Claude Code, Opus 5.5; EXP-019 trainings complete, NLL runs started).**
  - *Outages 4–5:* status polls found the second Spark unreachable 07:45–08:25Z and 11:26–11:46Z (deferred, ledger unchanged; the monitor kept its one-minute samples).
  - *`wild-stem-seed2`:* ended 14:26:15Z, exit 0, 122 steps, input and loss tokens as its arm's other seeds; fetched and admitted at the 14:27Z step. All six trainings admitted at first attempt (no failure, no retry).
  - *NLL:* `cap-nll-wild-free-seed0-exp019` launched 14:53:41Z; receipts committed with this entry. Spark time used 49.3 h of 60 (ledger).
  - **Disposition: continue** (the remaining NLL runs).
- **2026-10-12 (Claude Code, Opus 5.5; EXP-019 coordination complete).**
  - *Loop interval:* from 15:41Z the coordinator loop stepped every 2 min instead of 20 for the short NLL runs (owner question about idle wall time; How to run allows any interval ≤ 30 min; restarted between steps; idle time is not charged).
  - *NLL:* six runs, each 5.7–6.2 min, all exit 0 and admitted at first attempt (14:53Z–16:18Z). The coordinator reported `all jobs admitted` (exit 4) at 16:21:52Z.
  - *Totals:* twelve jobs, no failure, no retry, no stop; Spark time used 49.92 h of 60 (ledger, including 0.6 h of environment time). Final ledger copied to `results/coordinator-ledger.json` (SHA-256 `3b20a223…`); NLL receipts committed with this entry.
  - **Disposition: continue** (S5 cleanup, then local extraction, reproduction and analysis).
- **2026-10-12/13 (Claude Code, Opus 5.5; S5 cleanup; EXP-019 extraction).**
  - *S5:* at 16:22:46Z the four WildChat arm-text files on the second Spark were removed by `run_spark_sft.py cleanup` after the owner, regular-file and SHA-256 guards matched the local copies, then checked absent; receipt `results/receipts/s5-cleanup-2026-10-12.json` (committed `a9e4de5`). Adapters, logs and receipts stay.
  - *Extraction:* twelve L16 caches (six admitted adapters × fit set and C) at code `a9e4de5`, ≈44 min per adapter, 16:24Z → 21:49Z on 2026-10-12; Mac free disk ≥145.9 GiB throughout.
  - *Engineering failure (label-blind, no code change):* at ≈17:09Z the `wild-stem-seed0` fit-set load failed before the model loaded: a transient DNS failure (`[Errno 8] nodename nor servname`) on the Hub dataset lookup, and the `datasets` cache-config fallback also failed. No partial cache was written. Rerun at 18:06Z through a scratch wrapper that repeats the unchanged command only after a network error (up to eight attempts, 3 min apart) and stops on any other error; the first attempt completed. The two finished `wild-free-seed0` caches were reused unchanged; ≈1 h lost.
  - **Disposition: continue** (EXP-019 reproduction, then analysis).
- **2026-10-13 (Claude Code, Opus 5.5; EXP-019 run complete).**
  - *Reproduction:* passed at `62a4318` (EXP-014 base report and EXP-017's ten refit and fixed-readout reports exact; record committed `b85b805`).
  - *Analysis:* at `b85b805` (outputs committed `375dd5a`), 2 min 18 s. Results, Conclusion and Next written; Status `done`, Δ_stem `small` (+.0035 [95% −.0099, .0170; 90% −.0069, .0140], three seeds per arm). Reported: scaffold difference-in-differences −.0735 [−.0907, −.0564] under additivity, platform shift +.0005 [−.0137, .0148]. REGISTRY and STATUS updated.
  - *Limits carried:* every comparison with EXP-017 crosses platforms; three seeds per arm. EXP-018's and EXP-019's result review is still to come.
  - **Disposition: review** (one fresh combined Codex result review of EXP-018 and EXP-019, range `72ccf8d..HEAD`; then the owner packet).
- **2026-10-13 (Claude Code, Opus 5.5; combined result review of EXP-018 and EXP-019; owner packet).**
  - *Review:* Codex `gpt-6.1-sol` xhigh, fresh, cross-family, 22:00:12Z → 22:14:44Z on 2026-10-12, exit 0; prompt `0d0ec1e8…`; record [combined result review](2026-10-13-review-format-glimmer-results.md) (output `311bf414…`; stored verbatim except trailing spaces, which the pre-commit hook strips). Range `72ccf8d..c9c8a34` (16 commits; no code, config, test or lock change). Every number of both experiments reproduced exactly from stored caches and scores, and adapter identity held end to end. **Disposition: fix-before-use for `c9c8a34`**, three wording findings, no numerical or rule defect.
  - *Adopted:* (1, medium, interpretation) EXP-019's Next now states the additivity assumption, the within-platform contrast with its intervals and n, and that scaffold effects are not separated from interactions or a familiarity mechanism (corrected before use). (2, low) EXP-019 Results erratum: the coordinator log shows nine groups of failed polls (42 polls) whose first-failure-to-next-success spans sum to 14.09 h. The entries above of 2026-10-10 omitted three groups that day (08:47–09:27Z, 13:54–14:14Z, 18:35Z); the `wild-stem-seed1` launch waited ≈ 4.7 h. Every failed poll deferred with the ledger unchanged. (3, low) EXP-018 Results erratum: the black-box note describes a mean preference, not an answer frequency.
  - *Owner packet:* first item in `docs/TODO-for-human.md` (1 Strengthen planning, recommended; 2 close the pilot; 3 Stage 3 design route), carrying the review's limits. The backup item now lists the batch's new local artifacts (≈ 3.5 GiB).
  - **Disposition: review** (one targeted re-review of these fixes and the packet; then owner).
- **2026-10-13 (Claude Code, Opus 5.5; targeted re-review passed; batch deliverables complete).**
  - *Re-review:* Codex `gpt-6.1-sol` xhigh, fresh, 22:18:21Z → 22:22:24Z on 2026-10-12, exit 0; prompt `da0436e3…`; record [targeted re-review](2026-10-13-review-format-glimmer-results-2.md) (output `4ba3f628…`; stored verbatim except trailing spaces). Range `c9c8a34..d9e9d88`. All three findings resolved; the owner packet is accurate and decides nothing. **Disposition: pass for `d9e9d88`.**
  - *Adopted:* its one low editorial finding (the review entry above repeated numbers that live in the review record; removed).
  - *Batch state:* B-2026-10-10's scoped deliverables (EXP-018, EXP-019, their combined result review and the owner packet) are complete. No job of ours runs on either Spark; local artifacts are kept.
  - **Disposition: owner** (the first TODO item: 1 Strengthen planning, 2 close the pilot, 3 Stage 3 design route).
