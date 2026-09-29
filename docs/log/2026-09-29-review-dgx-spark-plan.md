# 2026-09-29: review of the DGX Spark plan session (ADR-0021/0022)

**Who:** Claude Code (Opus 5.5, high), `/review-step`.
**Scope:** commits `25153f5..056a93a`: the DGX plan session (`25153f5`, `6fb93a6`, `791f679`, `a3e524e`) and the owner's ADR-0022 answer (`056a93a`). Starting tree clean.

## What was done

- Read STATUS, TODO, ADR-0021, ADR-0022, the session log, and the diffs of ADR-0020 D4, literature §7 and `methods/compute.md`.
- `make check` at HEAD **failed**: `test_proposed_adr_has_open_owner_item`. The owner had ticked the ADR-0022 item (`B, NVFP4, Fast`) while the ADR was still `proposed`.
- Recomputed from primary sources:
  - Hub API (2026-09-29): all eight candidate rows of ADR-0022 (head revision, root-safetensors GiB, stored parameters by dtype, licence tag) reproduce exactly. Every head still equals the pin.
  - The KV cache is 20,480 bytes per token in bf16, from the upstream config at `995ad96e` (40 layers, 10 full-attention, 2 KV heads × 256).
  - LoRA: 79,953,920 parameters from the pinned OLMo config at `a81bae42` (4096/11008, 32 layers, 32 KV heads) and the frozen recipe (r = 32, seven projections); 21 bf16 adapters = 3.13 GiB.
  - S4 disk sums: 35.6 / 53.1 / 83.7 GiB. Memory: 119,106,268 kB = 113.6 GiB.
- Read the Gemma 4 licence page and the Gemma Prohibited Use Policy directly (not through a fetch summary).
- Scanned the added lines for hosts, IPs, ports and endpoints: none. `make check`'s `.env` test covers exact values.
- Not checked: the Spark inventory itself (no SSH from the review), the vLLM/NGC release notes and the vLLM issue (their statuses stay as recorded).

## Why

A step review of the plan session, as the owner asked, and an unrecorded owner answer that broke `make check`.

## Outcome

**Verdict: good.** The session stayed read-only on a shared host, measured every size it used, and corrected both first-draft errors after the owner's questions: the Docker access statement, and bf16 Gemma proposed without searching other publishers' quantisations. It kept ADR-0022 an amendment with a clear option 0. No threshold, recipe value, result or manifest changed.

Findings and edits (this commit):
1. **Unrecorded owner answer (mechanical, fixed).** ADR-0022 is now accepted with B/NVFP4/Fast. Its Decision pins the rewriter (`a19cfe00…`), the bf16 fallback (`4d7ae498…`) and the judge (`1c3f884b…`), and states what the builds still pin. The following were updated:
   - the ADR-0020 D4 pointer (the Generator/Identity bullets are superseded where they name the private server and the same-model validation);
   - `methods/compute.md` and `methods/datasets.md` §5.2 step 3;
   - the ADR-0021 Decision's two stale conditional sentences;
   - TODO: the answer is recorded, and the server-identity item is closed as superseded;
   - STATUS: Blocked item 2 removed; Next 1 and 2 and Known gaps updated.

   This recording is a reviewer action on an explicit tick. It adds no choice.
2. **Licence claim corrected (scientific record).** The licence page the Gemma card links is the plain Apache-2.0 text and does not incorporate the Prohibited Use Policy. The policy (2024-02-21) appears only in site navigation and has no clause on training models or research rewriting. ADR-0022's table and Costs, and literature §7, now say so, with status verified; a reviewer note is added. A remaining practical point: refusals or safety rewrites of harmful WildChat prompts are acceptance failures that the pilot must count per direction.
3. **Misquote fixed.** ADR-0022 said Q2 option 1 "preferred a different judge 'if only one model is available'". The owner item says the judge should differ, and that the same model is allowed only if one model is available.
4. **Open for the environment build (in STATUS Next 1, and in the ADR note).** For Gemma, the fallback order among MoE backends (VLLM_CUTLASS, Marlin) before bf16 is not written down. The build fixes it before the first attempt.
5. **Not edited, noted.** The session log's "What was done" still lists the first-draft options (E1 = NGC, E2 = `uv`); its Outcome and ADR-0021 give the final E1 = existing image / E2 = NGC / E3 = `uv`. ADR-0021's inventory names other users' service kinds on the shared host; its own S3 records only counts for runs. This is harmless but worth keeping in mind for later inventories.
6. **Process.** The session tried to pass the `.env` sudo password to a read-only `sudo docker` call; the permission layer refused it, and ADR-0021 now says agent sessions do not use `sudo`. This is recorded here so that no later session retries by another route.

After the edits `make check` passes. REGISTRY is untouched; no experiment was involved.

Full review: not due (3/12 reviews since `e22eaf3`; next gate: the first Stage 2 pre-registration, or the trainer smoke as the first measured SFT run).

## Open questions

- Gemma 4 on the pinned community vLLM image with NVFP4 MoE kernels on sm_121 is unverified. The environment build is the first real test. On engineering failure, the fallback chain ends at option A.
- The manual-validation n and stop rule for B, including response congruence, must be fixed before any pilot output is read.
