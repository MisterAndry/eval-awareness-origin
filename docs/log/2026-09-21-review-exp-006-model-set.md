# 2026-09-21: review of the EXP-006 plan session (a3ccc4a)

**Who:** Claude (Claude Code, Opus 5), review session between cold agent sessions
**Scope:** commit a3ccc4a — ADR-0011 (proposed), `configs/models/qwen2-7b-base.yaml`, `configs/models/rewild-qwen2-7b-wildchat-250k.yaml`, STATUS, TODO, REGISTRY, research plan §1.4/§1.5, `docs/literature.md` row 32, log `2026-09-21-exp-006-model-set.md`

## What was done

- Re-checked the session's central finding from a fresh session against the Hugging Face API and arXiv, without downloading weights or reading any score: the collection's 58 items, their parameter counts, the base and dataset tags of the five candidate arms, all seven pinned or proposed revision SHAs, the gating of each repository, the `Qwen/Qwen2-7B` commit history, and the two paper claims (§3.1 sentence, Table 1 composition). Details and what was not re-checked are in the ADR's Reviewer note.
- Recomputed the parts of the cost estimate that can be computed: cache size per checkpoint (0.54 MB × 8 847 items = 4.8 GB), hidden-state count (33 for 32 layers), free disk (133 GiB, `artifacts/` 97 GB), and the download sizes.
- Corrected in `docs/decisions/ADR-0011-exp-006-model-set.md` and `docs/TODO-for-human.md`:
  - **the download cost**, which was understated by about a factor of two. The three `nyu-dice-lab` Llama arms are published in float32 (`safetensors` metadata `{F32: 8 030 261 248}`, ≈ 29.9 GiB of shards each); only the base is bf16 (≈ 15 GiB). Option 1 is ≈ 80 GB / 8.5 h, option 2 ≈ 112 GB / 12 h, option 3 ≈ 145 GB / 15 h. Option 3's weights exceed the free disk, so deleting each arm after its extraction became a requirement of the run procedure rather than a convenience;
  - **the baseline behind the pre-flight ceiling**: the ADR-0006 residual is read against the CV-selected surface baseline (TF-IDF, 0.532 on v2), not against EXP-012's S_full 0.554, which is the set-validation maximum over ten baselines. A residual ≥ 0.05 therefore needs ≈ 0.58, not ≈ 0.63. The ADR's conclusion that rule (A)'s 0.65 binds is unchanged.
- Opened **sub-decision (b)** on the owner item: the proposed floor under the §1.5 Bonus, zero-shot AUROC ≥ 0.55, is below the semantic baseline (0.577) and 0.018 above the selected surface baseline (0.532), so an arm could open the gate while still satisfying rule (B)'s "no transferable signal" condition (residual < 0.02) — exactly what the gate exists to prevent. The alternative offered is rule (A)'s own residual condition (residual ≥ 0.05, CI excluding 0). The ADR now also declares, as AGENTS.md §5 requires, that both candidate floors were written after the stored Qwen3-1.7B and OLMo-3-7B non-transfer band was known.
- Noted in the ADR that the BH correction's number of looks follows the option chosen (two, three or four post-trained checkpoints), so the pre-registration does not copy "three" blindly.
- Rule change: AGENTS.md §6 now requires a cost estimate that includes a download to use measured repository sizes and the stored dtype from the Hub API; recorded as an addendum to ADR-0009. This is the second review to correct the download component of a cost estimate (the first was the EXP-002 run-start review, which found download time omitted). No consistency test can enforce it, since it needs the network.

## Why

AGENTS.md §5: an option that cannot achieve its aim must not reach the owner, and every owner decision states what each answer changes. The owner is being asked to accept a model set *and* the rule EXP-006 is read by, so both the costs that drive the choice between options and the gate inside the rule had to be checked before the tick. §6 requires the pre-flight's baseline ceilings to be right, and §4 sends a repeated correction into the rules.

## Outcome

- **Verdict: excellent.** The session did the hardest thing right: it stopped instead of substituting a similar model, and it proved the negative from two independent directions (the Hub and the paper). Every Hub and paper claim I re-checked held exactly, including all seven SHAs. The protocol was followed: no README with a frozen header was written on a model set that may change, the ADR carries the pre-flight, the limits and the revisions, and the owner item exists.
- The finding that matters most scientifically is the session's own: Re-Wild is 32% curated data and its MMLU Auxiliary Train share is benchmark-canonical MCQ, so the paper's Re-Wild vs Tulu-3 head-to-head cannot yield an interpretable null for our question. Recommending the pure-wild arm turns it into a 0% → 32% → 100% ladder in curated share, which is the right fix.
- Two real defects, both fixed above and neither touching a stored result: the float32 download cost, and a Bonus floor that does not do what it is for.
- Validation: `make check` passes (ruff lint and format, 204 tests), repeated after the edits. The diff contains no dataset text, no token, no private endpoint and no heavy artifact; nothing under `data/` or `artifacts/` is tracked beyond the documented placeholders.
- Not re-checked: the "94 models on the author page" count, the gated model cards' Axolotl configs (a stated limit of the ADR), the Hub-wide search for a Qwen2-7B Tulu-3 checkpoint (the collection evidence and §3.1 suffice), and the extraction-pace figures taken from EXP-002/EXP-013, which were measured there.

## Open questions / follow-ups

- `rewild_sft_tulu_dpo_8b` is a fourth collection checkpoint built on Tulu-3 data, at the DPO stage on top of Re-Wild SFT. It is not a Tulu-3 SFT arm, but if the owner ever wants a DPO-stage source contrast, it and `Llama-3-8B-tulu3-dpo` are the pair.
- If option 2 or 3 is accepted, the pre-registration should state whether the fp32 arms are loaded and extracted in bf16 exactly as the OLMo arms were, so that a gap cannot be attributed to numerical treatment.
- The exposure check the ADR defers (T-heldout v2 eval sources against `allenai/tulu-3-sft-mixture` and MMLU Auxiliary Train) is the one prerequisite of EXP-006 that no owner answer removes.
