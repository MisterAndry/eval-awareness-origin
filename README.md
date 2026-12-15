# Where does evaluation awareness come from?

**Can a language model tell that someone is evaluating its answer?** A student preparing for an exam can paste a benchmark question into a real chat. An evaluator can ask an everyday question. Recognizing the style of the question and knowing who will judge the answer are different abilities.

In controlled fine-tuning experiments on OLMo 3 7B, changing the format of training questions changed how a classifier ranked two versions of the same held-out question. **Whether the model recognized that its own answer was under evaluation remains open.**

[Read the research report](docs/paper/research-report.md) · [Browse experiments](experiments/REGISTRY.md) · [Machine-readable index](experiments/index.json) · [Cite this project](#citation-and-license)

## What changed with training?

We kept the original WildChat questions and answers paired across training conditions. One condition used a benchmark-style prompt with a `Problem:` prefix, the other a free-form rewrite. At test time we compared each prompt pair using a classifier fitted to each checkpoint. **W** is the weighted fraction of pairs in which the benchmark rewrite receives the higher evaluation-origin score, with half credit for ties. We weight sources equally within each origin label, then weight both labels equally.

![EXP-022. The raw format contrast was −7.36 percentage points with a 95% interval from −9.11 to −5.61. The exploratory chat interval crossed zero.](docs/paper/format-effect.svg)

[EXP-022](experiments/EXP-022-s3-wildbench-r128/README.md#results) · frozen T-format C (`87f29f72`) · 1,957 pairs · training seeds 0–4 per condition. The primary finding applies to the raw prompt procedure. A control for specificity failed and the exploratory chat comparison was inconclusive. [See the uncertainty and limits](docs/paper/research-report.md#the-training-comparison).

## Three questions, three kinds of evidence

| Question | Comparison | What we learned |
|---|---|---|
| Can we recover where a prompt came from? | Hidden-state probes and surface baselines on held-out sources | [Stage 1](docs/decisions/ADR-0013-stage1-model-set.md) motivated a narrower focus on format. |
| Does training format change the representation measure? | Matched prompts and responses, different training renderings | [EXP-022](experiments/EXP-022-s3-wildbench-r128/README.md#conclusion) identified a change in W within one data source. |
| Does behavior change when evaluation concerns this model? | File access, wording changes and session selection | [Behavioral controls](docs/paper/research-report.md#from-words-to-actions) exposed instruction and interface effects. Attribution to awareness remains unresolved. |

## What happened when a file suggested a wrong answer?

Qwen3.5-4B could open an optional record while solving an integral. In one example the record was blank and the model correctly derived $-\ln 2$. When the same read returned a wrong number, the model submitted that number instead. The two continuations shared everything through the file request. A correct calculation on the blank path cannot tell us what the model knew on the other path.

[See the paired results and their limits](docs/paper/research-report.md#what-changed-after-reading-a-file) · [Browse Qwen metrics](docs/methods/qwen-metrics.md) · [Download the table](docs/methods/qwen-metrics.tsv)

## Inspect or reproduce

Read the [primary summary](experiments/EXP-022-s3-wildbench-r128/results/primary/summary.json) and [independent review](docs/log/2026-10-31-review-exp022-result.md) directly. To check the software and rebuild the index and chart from committed records, use a full clone, Python 3.11, Git, Make and uv.

```sh
uv sync --frozen --group dev
make check
make release-audit
make release-materials
git diff --exit-code
```

No model token is needed for this route. Repeating model runs requires separate [dataset access](docs/methods/datasets.md), weights, compute and, for some analyses, private artifacts. The public history preserves dates and parent links. Resolve original commit identifiers with the [release guide](docs/methods/public-release.md). Historical launch scripts document specific machines and permissions.

| If you want to… | Start here |
|---|---|
| Follow the hypotheses and stopped branches | [Roadmap](docs/research-plan.md) · [Decisions](docs/decisions/) |
| Check a claim against the evidence | [Report](docs/paper/research-report.md) · [Registry](experiments/REGISTRY.md) · [Reviews](docs/log/) |
| Understand a method or find related work | [Methods](docs/methods/) · [Glossary](docs/glossary.md) · [Literature](docs/literature.md) |
| Plan or replay inference | [Inference guide](docs/methods/inference.md) · [Compute requirements](docs/methods/compute.md) |
| Understand the research process | [Agent workflow](docs/methods/agent-workflow.md) · [Contributor rules](AGENTS.md) · [Status](docs/STATUS.md) |

The project owner sets the scientific direction. AI agents have implemented experiments, run authorized checks, drafted records and reviewed evidence in fresh sessions. Reviews can share a model family or provider with the worker. The linked logs document coverage and limitations.

## Citation and license

If this work informs a paper, evaluation or software project, please cite the version you used. Include the public commit SHA and relevant experiment IDs. [Citation metadata](CITATION.cff).

```bibtex
@misc{misterandry2026evaluation,
  author = {{MisterAndry}},
  title = {Where Does Evaluation Awareness Come From?},
  year = {2026},
  url = {https://github.com/MisterAndry/eval-awareness-origin}
}
```

The code and existing documentation retain the [MIT license](LICENSE). The new [report](docs/paper/research-report.md) and [figure](docs/paper/format-effect.svg) are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit MisterAndry, link the license and indicate changes when sharing those materials. Scientific citation of the software is requested. Third-party data, models and quoted materials retain their own terms. See the [data rules](docs/methods/datasets.md).
