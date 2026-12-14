# eval-awareness-origin

**Research question.** Where does *evaluation awareness* in language models come from: the tendency to recognise "this looks like a test" and to behave differently because of it? Working hypothesis: a large part of the measurable signal is a *distribution-shift artifact* (benchmark-canonical format and genre) that is induced or amplified during supervised fine-tuning (SFT), rather than genuine situational understanding.

**Current direction.** [Assess Qwen3.5 suitability](docs/research-plan.md#qwen35-behavioral-feasibility) for studying whether evaluation of a model's own actions changes its behavior and how additional SFT affects that sensitivity. First establish reliable ordinary tool use and session selection. Further OLMo behavioral diagnostics and training are paused under [ADR-0101](docs/decisions/ADR-0101-qwen-behavioral-feasibility.md).

**Earlier work.** The [research plan](docs/research-plan.md) distinguishes source classification, paired format rankings and observed actions. The original OLMo-3-7B source × format factorial remains deferred.

**Status:** see [docs/STATUS.md](docs/STATUS.md).

## Start here

| If you want to… | Read |
|---|---|
| know what to do next | [`docs/STATUS.md`](docs/STATUS.md) |
| plan, run or replay inference | [Inference guide](docs/methods/inference.md) |
| understand the full plan, decision rules and budgets | [`docs/research-plan.md`](docs/research-plan.md) |
| check what is already known and what is new | [`docs/literature.md`](docs/literature.md) |
| understand a method (probes, datasets, SFT recipe, statistics, compute) | [`docs/methods/`](docs/methods/) |
| see why a fixed choice was made | [`docs/decisions/`](docs/decisions/) |
| contribute as an agent or a human | [`AGENTS.md`](AGENTS.md) |
| see every experiment planned or run | [`experiments/REGISTRY.md`](experiments/REGISTRY.md) |
| look up a term | [`docs/glossary.md`](docs/glossary.md) |

## Quick start

```bash
make setup             # uv sync (dev group) + pre-commit hooks
cp .env.example .env   # add HF_TOKEN
make check             # ruff + pytest
make help              # all targets
```

Some datasets are gated on Hugging Face and one is encrypted by its authors; [`docs/TODO-for-human.md`](docs/TODO-for-human.md) lists the manual steps.

## Layout

```
AGENTS.md               repository entry point for agents and contributor rules
docs/                   STATUS, research plan, literature, methods, decisions (ADRs), session log, templates, archive
configs/                YAML for models, datasets, probes, and the frozen SFT recipe + conditions
src/evalaware/          package: data, activations, probes, blackbox, sft, evals, stats, utils
scripts/                thin CLIs around the package
experiments/            REGISTRY.md + one folder per experiment (README, config, small results)
tests/                  unit tests for everything that computes a number
data/, artifacts/       gitignored; READMEs explain how to regenerate and where heavy files live
notebooks/              exploration only; never a source of truth
```

## License

MIT for the code and documentation in this repository. Datasets and models keep their own licences; see [`docs/methods/datasets.md`](docs/methods/datasets.md) before redistributing anything derived from them.
