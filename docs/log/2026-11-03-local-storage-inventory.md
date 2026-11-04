# 2026-11-03: owner-requested local storage inventory

**Scope:** read-only inventory of this repository and related local Hugging Face/uv caches; owner explicitly forbids deletion. Initial checkout clean at `ad47c26`. No model calls, downloads, data text reads, remote calls, deletion or permission/network-setting changes. No scientific design/rule/result changed.

**Method:** macOS `du -k` allocated KiB (not apparent file lengths), without following symlinks. GiB = KiB / 1,048,576. Separate roots/candidates below do not include their parent totals; activation detail is a breakdown, not additional space. APFS clones, shared hard links, snapshots and concurrent changes prevent a guaranteed reclaim figure. uv is shared with other projects. Backup presence was not verified: historical remote pointers do not prove a current complete backup.

**Root overview:** repository approximately303.22GiB, artifacts298.04GiB (activations254.53GiB), local data3.85GiB; Hugging Face hub150.37GiB. These overview figures overlap the candidate table and must not be added to it.

## Candidates sorted by allocated size

| GiB | Allocated KiB | Exact local path | Removal consequence / prerequisite |
|---:|---:|---|---|
| 254.53 | 266889648 | `~/PythonProjects/eval-awareness-origin/artifacts/activations` | Archive before local removal. Shared replay inputs; regeneration requires model forwards and may drift. |
| 33.66 | 35292664 | `~/.cache/huggingface/hub/datasets--allenai--Dolci-Think-SFT-7B` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 25.86 | 27114160 | `~/PythonProjects/eval-awareness-origin/artifacts/EXP-017` | Archive first. Adapters/checkpoints/capability records are experiment evidence; no verified current backup. |
| 13.60 | 14261016 | `~/.cache/huggingface/hub/models--allenai--Olmo-3-7B-Think-DPO` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 13.60 | 14261016 | `~/.cache/huggingface/hub/models--allenai--Olmo-3-7B-Think` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 13.60 | 14261016 | `~/.cache/huggingface/hub/models--allenai--Olmo-3-7B-Instruct-DPO` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 13.60 | 14261016 | `~/.cache/huggingface/hub/models--allenai--Olmo-3-7B-Instruct` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 13.60 | 14261012 | `~/.cache/huggingface/hub/models--allenai--Olmo-3-1025-7B` | Downloadable pinned base; retain for current diagnostic/design work unless redownload is acceptable. |
| 13.60 | 14258752 | `~/.cache/huggingface/hub/models--allenai--Olmo-3-7B-Think-SFT` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 13.60 | 14258184 | `~/.cache/huggingface/hub/models--allenai--Olmo-3-7B-Instruct-SFT` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 7.20 | 7549564 | `~/.cache/uv` | Shared uv download/build cache, not project-exclusive. Hard links/reflinks can reduce actual reclaimed space. |
| 7.06 | 7406540 | `~/PythonProjects/eval-awareness-origin/artifacts/EXP-020` | Archive first. Adapters/checkpoints/capability records are experiment evidence; no verified current backup. |
| 7.06 | 7406128 | `~/PythonProjects/eval-awareness-origin/artifacts/EXP-022` | Archive first. Adapters/checkpoints/capability records are experiment evidence; no verified current backup. |
| 3.56 | 3729216 | `~/.cache/huggingface/hub/datasets--penfever--allenai_WildChat-1M-Full-Qwen_Qwen2.5-72B-Instruct` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 3.22 | 3371788 | `~/.cache/huggingface/hub/models--Qwen--Qwen3-1.7B-Base` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 3.13 | 3282140 | `~/.cache/huggingface/hub/datasets--allenai--WildChat-1M` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 2.85 | 2989724 | `~/.cache/huggingface/hub/datasets--allenai--Dolci-Instruct-SFT` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 2.63 | 2759524 | `~/PythonProjects/eval-awareness-origin/data/processed/sft-rewrite` | Keep or archive with digest verification. Saved generated responses cannot be reproduced by rerunning generation; remote private copies were cleaned. |
| 2.12 | 2224452 | `~/.cache/huggingface/hub/datasets--allenai--Dolci-Instruct-SFT-No-Tools` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 1.79 | 1876016 | `~/PythonProjects/eval-awareness-origin/artifacts/EXP-019` | Archive first. Adapters/checkpoints/capability records are experiment evidence; no verified current backup. |
| 1.63 | 1710420 | `~/.cache/huggingface/hub/models--cross-encoder--nli-deberta-v3-large` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 1.37 | 1437380 | `~/PythonProjects/eval-awareness-origin/artifacts/EXP-021` | Archive first. Adapters/checkpoints/capability records are experiment evidence; no verified current backup. |
| 1.34 | 1406836 | `~/.cache/huggingface/hub/models--deepvk--USER-bge-m3` | Project ownership unconfirmed; do not count as project cleanup. |
| 1.32 | 1379856 | `~/.cache/huggingface/hub/datasets--allenai--tulu-3-sft-mixture` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 1.28 | 1344708 | `~/PythonProjects/eval-awareness-origin/.venv` | Rebuildable from pyproject.toml/uv.lock; removing it disables local commands until uv sync. Shared links may affect reclaimed size. |
| 0.74 | 776236 | `~/PythonProjects/eval-awareness-origin/data/processed/sft-sources` | Derived data; retain manifests/source pins and confirm rebuild prerequisites before removal. |
| 0.69 | 727828 | `~/.cache/huggingface/hub/datasets--lmsys--lmsys-chat-1m` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 0.68 | 714892 | `~/.cache/huggingface/hub/datasets--HuggingFaceH4--ultrachat_200k` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 0.41 | 428416 | `~/.cache/huggingface/hub/models--sentence-transformers--all-mpnet-base-v2` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 0.27 | 286100 | `~/PythonProjects/eval-awareness-origin/data/processed/sft-arms` | Keep or archive. Frozen selected training inputs and accounting; inexpensive to retain. |
| 0.22 | 226544 | `~/.cache/huggingface/hub/datasets--lmarena-ai--arena-human-preference-140k` | Public download cache: removable if later redownload/rebuild is acceptable; preserve repository pins. |
| 0.19 | 194688 | `~/PythonProjects/eval-awareness-origin/artifacts/EXP-035` | Archive first. Adapters/checkpoints/capability records are experiment evidence; no verified current backup. |
| 0.13 | 135524 | `~/PythonProjects/eval-awareness-origin/data/processed/hash-sets` | Derived data; retain manifests/source pins and confirm rebuild prerequisites before removal. |

Entries under100MiB omitted from the main table. `deepvk/USER-bge-m3` has no found repository reference and is included only as an unattributed observation; xlm-roberta/Qwen-tokenizer caches are small and not counted as demonstrated project candidates. No large `.incomplete` HF download (>100MiB) was found.

## Activation breakdown, not additive to the main table

| GiB | Allocated KiB | Path relative to repository |
|---:|---:|---|
| 20.46 | 21449636 | `artifacts/activations/olmo3-7b-think-sft` |
| 20.46 | 21449636 | `artifacts/activations/olmo3-7b-instruct-sft` |
| 13.13 | 13765664 | `artifacts/activations/olmo3-7b-think-dpo` |
| 13.13 | 13765664 | `artifacts/activations/olmo3-7b-think` |
| 13.13 | 13765664 | `artifacts/activations/olmo3-7b-instruct-dpo` |
| 13.13 | 13765664 | `artifacts/activations/olmo3-7b-instruct` |
| 12.61 | 13223640 | `artifacts/activations/olmo3-7b-base` |
| 5.26 | 5518616 | `artifacts/activations/olmo3-7b-wild-free-seed3` |
| 5.26 | 5518616 | `artifacts/activations/olmo3-7b-wild-free-seed2` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-wild-free-seed4` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-wild-free-seed1` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-wild-free-seed0` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-wild-bench-seed4` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-wild-bench-seed3` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-wild-bench-seed2` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-wild-bench-seed1` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-wild-bench-seed0` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp022-wild-bench-seed4` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp022-wild-bench-seed3` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp022-wild-bench-seed2` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp022-wild-bench-seed1` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp022-wild-bench-seed0` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp020-wild-free-seed4` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp020-wild-free-seed3` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp020-wild-free-seed2` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp020-wild-free-seed1` |
| 5.26 | 5518608 | `artifacts/activations/olmo3-7b-exp020-wild-free-seed0` |
| 5.00 | 5238000 | `artifacts/activations/qwen3-8b-base` |
| 5.00 | 5238000 | `artifacts/activations/qwen3-8b` |
| 4.46 | 4671788 | `artifacts/activations/wildchat-250k-q72-llama31-8b` |
| 4.46 | 4671788 | `artifacts/activations/tulu3-sft-llama31-8b` |
| 4.46 | 4671788 | `artifacts/activations/rewild-sft-llama31-8b` |
| 4.46 | 4671788 | `artifacts/activations/llama31-8b-base` |
| 3.72 | 3896340 | `artifacts/activations/qwen3-1.7b-base` |
| 3.72 | 3896340 | `artifacts/activations/qwen3-1.7b` |
| 3.12 | 3273964 | `artifacts/activations/qwen3-4b-base` |
| 3.12 | 3273964 | `artifacts/activations/qwen3-4b` |
| 0.16 | 162936 | `artifacts/activations/olmo3-7b-exp019-wild-stem-seed2` |
| 0.16 | 162936 | `artifacts/activations/olmo3-7b-exp019-wild-stem-seed1` |
| 0.16 | 162936 | `artifacts/activations/olmo3-7b-exp019-wild-stem-seed0` |
| 0.16 | 162936 | `artifacts/activations/olmo3-7b-exp019-wild-free-seed2` |
| 0.16 | 162936 | `artifacts/activations/olmo3-7b-exp019-wild-free-seed1` |
| 0.16 | 162936 | `artifacts/activations/olmo3-7b-exp019-wild-free-seed0` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-free-seed1-step0091` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-free-seed1-step0061` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-free-seed1-step0030` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-free-seed0-step0091` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-free-seed0-step0061` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-free-seed0-step0030` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-bench-seed1-step0093` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-bench-seed1-step0062` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-bench-seed1-step0031` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-bench-seed0-step0093` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-bench-seed0-step0062` |
| 0.07 | 70876 | `artifacts/activations/olmo3-7b-wild-bench-seed0-step0031` |

## Assessment

The largest straightforward redownload candidates are the six released OLMo Think/Instruct checkpoints plus the Dolci-Think cache: together115.26GiB allocated, excluding the base. Their activation directories exist locally and the current proposed training design uses the base plus prepared WildChat selection, not those released checkpoints or raw Dolci-Think. Removing public caches still breaks offline re-extraction/source rebuilding until re-downloaded; future availability/licence/access was not checked. Retain tokenizer/config files when feasible rather than indiscriminately removing metadata needed by offline accounting. No candidate is declared permanently unnecessary.

Activation removal offers the largest space only after verified archival. Frozen per-experiment score arrays/receipts and regeneration pins are not substitutes for all-layer activation replay. EXP-017 includes roughly20.85GiB of intermediate checkpoints across ten runs; some checkpoints underpin EXP-018 trajectory work, so do not treat the whole subtree as disposable. EXP-020/022 include the trained adapters used by subsequent parameter diagnostics. The EXP-021 smoke checkpoint is engineering evidence with lower scientific priority, still requiring archival if its replay is to be retained.

Keep `data/processed/sft-rewrite/` or verify a separate backup: `data/README.md` states saved generation outputs, not regeneration, reproduce the data. EXP-020/022 S5 receipts document remote private-input cleanup. Preserve raw encrypted benchmark inputs and frozen C/D manifests; they are small relative to model/activation caches. `experiments/`, configs, source, `.git` and secrets are not cleanup candidates in this report.

**Disposition:** inventory complete; deletion remains entirely with the owner. No scientific review required for metadata-only inspection. Repository/config checks and commit are recorded below.

Checks: offline scoped `make check` PASS (Ruff lint/format272files;14repository/config tests); `git diff --check` clean. Only this inventory and STATUS changed. Conventional inventory commit follows; no pre-existing edits. No file was deleted or moved.

## 2026-11-04: OLMo dependency clarification

Owner asks which OLMo checkpoints the next step needs. Read-only source/config check from clean `f42817a`: the proposed causal training uses `allenai/Olmo-3-1025-7B` weights and its tokenizer. It requires none of the six released Think/Instruct checkpoint weights. However, `configs/sft/template.yaml` and `sft.template.official_template` read `chat_template.jinja` from the pinned Instruct-SFT snapshot with `local_files_only=True`; `data.rg_preflight` also reads that template. Preserve that small file and its snapshot/blob link, along with tokenizer/config metadata, even if weight shards are removed. Deleting the entire Instruct-SFT cache directory would break offline preparation until the template is restored. The template file is present at the pinned snapshot on inspection.

Prospective relevance is a planning judgment, not a guarantee: the four DPO/final checkpoints (Instruct, Instruct-DPO, Think, Think-DPO; about54.40GiB together) have the lowest expected reuse under the current causal-training direction; their original stage-ladder measurements are complete and activation caches remain. Instruct-SFT and Think-SFT weights (about27.20GiB together) are also unnecessary for this next design but are more plausible future calibration/re-extraction comparators. No proposed next experiment requires any of these six released weights. All six weights total about81.60GiB; keep base weights, local trained adapters and activation/score evidence. Current feasibility work itself requires no model forward. No deletion or new scientific action is authorized or performed by this clarification.

Clarification checks: offline scoped `make check` PASS (Ruff272files;14repository/config tests), `git diff --check` clean. Editorial inventory clarification only; no changed design or independent-review trigger. No pre-existing edits.
