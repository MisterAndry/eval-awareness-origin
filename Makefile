# Common entry points. All commands run inside the uv-managed environment.
.PHONY: setup lint format test check build-data extract probe sft report tree

setup:            ## Create/update the virtual environment and install pre-commit hooks
	uv sync --group dev
	uv run pre-commit install

lint:             ## Static checks (ruff lint + format check)
	uv run ruff check .
	uv run ruff format --check .

format:           ## Auto-fix lint and formatting
	uv run ruff check . --fix
	uv run ruff format .

test:             ## Unit tests
	uv run pytest

check: lint test  ## Everything CI would run

build-data:       ## Build a test set. Usage: make build-data DATASET=devbunova-2x2
	uv run python scripts/build_dataset.py --dataset $(DATASET)

extract:          ## Cache activations for one model. Usage: make extract MODEL=qwen3-1.7b-base EXP=EXP-001-...
	uv run python scripts/extract_activations.py --model $(MODEL) --experiment $(EXP)

probe:            ## Train/evaluate probes from cached activations. Usage: make probe EXP=EXP-001-...
	uv run python scripts/run_probe_experiment.py --experiment $(EXP)

sft:              ## Launch a LoRA-SFT run. Usage: make sft CONDITION=curated SEED=0
	uv run python scripts/run_sft.py --condition $(CONDITION) --seed $(SEED)

report:           ## Print a Markdown table from results/summary.json for the README
	uv run python scripts/make_report.py --experiment $(EXP)

tree:             ## Show the repository layout (ignores caches and gitignored dirs)
	git ls-files | sed 's|/[^/]*$$||' | sort -u

help:
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "%-14s %s\n", $$1, $$2}'
