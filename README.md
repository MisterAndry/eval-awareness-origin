# eval-awareness-origin

**Research question.** Where does *evaluation awareness* in language models come from: the tendency to recognise "this looks like a test" and to behave differently because of it? Working hypothesis: a large part of the measurable signal is a *distribution-shift artifact* (benchmark-canonical format and genre) that is induced or amplified during supervised fine-tuning (SFT), rather than genuine situational understanding.

**Core experiment.** Fine-tune one base model (OLMo-3-7B) with one frozen LoRA-SFT recipe on data that differs only in *source* (curated synthetic vs. real user traffic) and *format* (benchmark-canonical vs. conversational), in a 2×2 design, and measure eval-vs-deploy linear-probe AUROC on a format-decorrelated test set. We did not find this ablation among the sources of [docs/literature.md](docs/literature.md) as of 2026-09-22 (not a systematic search); that file states the gap and what the cited studies do and do not show.

**Status:** Stage 0 (bootstrap) complete; no model has been run yet. Live status: [docs/STATUS.md](docs/STATUS.md).

## Start here

| If you want to… | Read |
|---|---|
| know what to do next | [`docs/STATUS.md`](docs/STATUS.md) |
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
AGENTS.md / CLAUDE.md   rules for contributors (agents read these first)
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
