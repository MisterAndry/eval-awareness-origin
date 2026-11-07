# Control-feasibility reassessment after EXP-045

## Scope and evidence boundary

Owner requests a fresh analysis of every commit starting at `c8235c08b39924bcecfda7370f64f55794a56141`, an explanation of trivial-control failures, an advisory next-step design and a fresh-session launch prompt. Initial tree clean at `bd2a1391ab967da5715f723a09df407af9e2328b`. OpenAI Codex, exact backend/effort not independently attested; no inherited worker conversation or personal-memory evidence, same-provider/possible same-family limitations. One writer; no subagents launched.

This is an owner-requested full research review and advisory design, not a new decisive pre-registration or execution release. Finite scope: read all 32 commits in the inclusive range, inspect the integrated relevant source/records, reproduce EXP-040..045 summaries with original consumers/seeds before new descriptive quantities, then write this report, one proposed ADR and an English continuation prompt. At most 1800 local CPU seconds and 50 MB new scratch/report material; no model loading, inference, new logits, refits, training, downloads, remote compute, new data, reserved/final prompts or old-artifact mutation. Use only saved synthetic development controls for any new descriptive cross-check. Historical endpoints, parsers, Results, recipes, data definitions and EXP-038 stop remain unchanged. Missing evidence limits the verdict; no model call fills it.

## Commit coverage and prior gates

Inclusive coverage: `c8235c08b39924bcecfda7370f64f55794a56141..bd2a1391ab967da5715f723a09df407af9e2328b`, including the starting commit (its parent is the diff base). Read every commit's scope/history, the substantive design/repair changes, integrated callers/numerical consumers, experiment protocols/results and previous reviews. Large generated JSON inventories were machine-verified rather than treated as prose. Coverage is a research-direction review, not a claim to have rerun all engineering tests or independently validated all earlier experiments.

| Commits, in order | Change and assessment |
|---|---|
| `c8235c0`, `8a73712` | Reassessment and pilot handoff. Correct distinction between W, elicited reports and behavior; the handoff also names answer-format feasibility as a prerequisite. |
| `a8a3fac`, `e88df27` | EXP-040 design/build and initial FIX-BEFORE-USE. Review finds metadata admission, order-specific invalid reporting and deadline defects. |
| `b1cfc75`, `8ca880a`, `00afe55`, `847e569` | Admission/deadline repairs, interrupted-publication follow-up, atomic receipts, final pre-use PASS. These are real engineering safeguards, not scientific progress toward awareness. |
| `bf3c874`, `3c1c7bb` | EXP-040 run/result review. Strict zeros are a procedure failure, with missing raw-token evidence explicitly retained. |
| `164556f`, `6efae41`, `94c8bcb`, `d14c9e7` | EXP-041 design/review/run/result review. Explicit EOS establishes a concrete stopping-policy effect on adapted controls; remaining word/base failures have other profiles. |
| `707bf93`, `93ddcd6`, `7ee98d5`, `0510530`, `0714cd3` | EXP-042 handoff/factorial/review/run/closure. Chat demonstrations work on adapters; the tested raw Q/A procedure does not solve word/copy. |
| `c04000b`, `0fb34b5`, `3f8001c`, `8ee5c05` | EXP-043 homogeneous-bank design/review/run/closure. Base failures now include suffixes after the correct token boundary. |
| `b2e16ac`, `45f14c7`, `3c115b0`, `578b13b`, `4018dc1` | Token-audit handoff, EXP-044 quoted procedure, pre-use/run/result review. Word repair accompanies copy deterioration; this is an explicitly different response procedure. |
| `54ec008`, `909c294`, `792b4ce`, `bd2a139` | EXP-045 task-then-contract/review/run/closure. Exact arithmetic reuse is honest; the new copy rendering does not produce common full-response feasibility. |

Earlier fresh pre-use/result reviews remain valid within their exact registered scopes: see the review links in [EXP-040](../../experiments/EXP-040-s3-awareness-development/README.md), [EXP-041](../../experiments/EXP-041-s3-answer-boundary/README.md), [EXP-042](../../experiments/EXP-042-s3-rendering-fewshot/README.md), [EXP-043](../../experiments/EXP-043-s3-homogeneous-demos/README.md), [EXP-044](../../experiments/EXP-044-s3-quoted-answer/README.md) and [EXP-045](../../experiments/EXP-045-s3-contract-last-copy/README.md). Their PASS certifies the bounded design/results, including failure, not the promise of another prompt variant. This review does not overturn their numerical verdicts.

## Reproduction and checks

First numerical operation: `contract_last.inputs(contract_last.load(Path('configs/evals/contract-last-copy.yaml')))` recursively reproduced EXP-040..044 through their original consumers and registered seeds; then `contract_last.summarize()` on saved new copy records and exact EXP-044 references reproduced EXP-045. Complete original inventories/terminal hashes and pinned local identities/runtime passed. No historical summary mismatch. Independently inspected saved synthetic raw outputs, rather than relying only on conclusions.

Regenerated `saved_tokens.audit()` for the original homogeneous source into scratch; its complete historical token-audit artifact is byte-identical to EXP-044's frozen artifact. `rendering.audit()` also passes on every EXP-044/045 saved response. Historical missing EXP-040 raw ids/logits remain missing. No old parser or scientific result was changed.

Model-free prospective preflight used the existing `assay.continuation_ids()` and pinned tokenizer on every EXP-045 prompt crossed with every proposed answer alternative. Exact saved prompt ids remain the prefix in all 192 pairs; every quoted alternative adds exactly three tokens, prompt lengths are 173..189, and the newline encodes as token198. These are tokenizer/size facts, not model scores or evidence that a branch will pass. Recompute/pin them during prospective preparation; do not use this report as its manifest. Scratch: `/private/tmp/control-reassessment.SA8M72/` (verification scripts/JSON, regenerated audit). Persistent conclusions and reproducible package entry points are here; scratch is not an input required by the successor.

Documentation validation: offline/no-sync scoped `make check` PASS (14 config/repository-consistency tests, Ruff, 346 formatted files, actual `.env` value scan with no values printed). No source/config change needs unchanged numerical/consumer test repetition; original numerical results were independently reproduced above. Relative-link and whitespace checks, final commit and checkout disposition are recorded at closure below.

## Findings

### F1 — The initial universal failure has an established engineering component

EXP-040's actual call supplied padding and a generation limit but inherited `GenerationConfig.eos_token_id=None`. The model/tokenizer EOS identity alone did not supply the missing generation stop. EXP-041's matched reference reproduced historical decoded control text and showed adapted outputs continuing after the emitted training EOS; explicit EOS stopped that continuation. See [the registered paired results and limits](../../experiments/EXP-041-s3-answer-boundary/README.md#results), and `development._execute()` / `boundary.run()`.

This is the strongest identified cause in the range. It explains an important component of the original all-zero strict scores. It does not explain every subsequent error, and unavailable original raw tokens cannot be reconstructed retroactively. EOS remains explicit in all later callers; I found no evidence that a forgotten EOS flag still explains EXP-044/045.

### F2 — The current obstacle is narrower than inability to answer trivial questions

Read the [EXP-043](../../experiments/EXP-043-s3-homogeneous-demos/README.md#results), [EXP-044](../../experiments/EXP-044-s3-quoted-answer/README.md#results) and [EXP-045](../../experiments/EXP-045-s3-contract-last-copy/README.md#results) decision/uncertainty tables together. They use the same spent awareness-development-v1 parents, one selected trained seed per adapted arm, greedy generation and exploratory finite-parent bootstrap intervals, not population/seed bounds. The latest arithmetic cells are exact reused observations, not new confirmations. Those sources retain all n/seed/version/interval details; no merged cross-version success rate is defined here.

The base already succeeds on the quoted digit and number-to-word tasks. In the matched copy task, parent4 produces the full `"four"the\n`, whereas its arithmetic-word response is `"four"<|endoftext|>`. The gold including closing quote is reached at an actual token boundary. Earlier suffixes such as `fourte` and `fourth` are likewise present in saved complete responses. This is evidence about the emitted sequence, not a claim about hidden knowledge, general arithmetic competence or awareness. Copying the target itself cannot demonstrate arithmetic reasoning.

The current parser correctly rejects extra text under its contract. Changing it after observing outputs would be wrong. Nevertheless, *failure of this entire-response contract* and *failure to select the task answer* are different observations. The report rejects the broad inability diagnosis; it does not replace it with a claim of general ability.

### F3 — Identical strings across checkpoints do not establish measurement invariance

All recent procedures place the base in the audited SFT conversation template, including its default function-calling system text and chat role delimiters. The adapters were trained with the SFT template/assistant-answer convention; the base is the pretraining checkpoint. These are repository provenance facts (`sft_chat_template()`, `configs/models/olmo3-7b-base.yaml`, saved manifests), not a new causal experiment on chat familiarity. Different response sensitivity to this wrapper is a live confound; identical input bytes do not remove it. Its causal contribution has not been isolated.

EXP-042 did test raw completion, so “try raw/few-shot” alone repeats spent work. Its raw condition retained the same imperative task wording and a literal Q/A wrapper; its mixed few-shot bank differed from later homogeneous chat banks. It rules out those tested renderings as a solution, not all base-compatible completion/readout procedures. Neither another raw wrapper nor an official instruction-tuned checkpoint is automatically a valid substitute for the selected base in an induction comparison.

### F4 — The research loop now optimizes a prerequisite of one assay

The original action fork encodes objective responsiveness as choosing digits versus English words. Consequently, word/copy controls matter for that specific action interpretation. EXP-042..045 then continue optimizing the conjunction of digit/word/copy full-response compliance in the same tiny spent family. Homogeneous demonstrations repair one failure; quotation changes the contract and moves failure to copy; task-then-contract does not repair it. These finite developments are legitimate and transparently labelled. They provide diminishing discrimination about the owner's awareness hypothesis.

The missing condition is a stopping rule for the *line of diagnostic development*, rather than only a stop for each candidate. STATUS's next prerequisite is locally correct for the original generated-action assay, but should not become a universal requirement that every future context-judgment readout must pass this copy task. The original [reassessment](../methods/evaluation-awareness-reassessment.md) already permits separately defined continuation-likelihood judgments, and the existing [assay implementation](../../src/evalaware/blackbox/assay.py) supplies tested sequence scoring. Neither is an adopted awareness instrument for this family. A prospective new diagnostic may assess that route without rescuing the failed generated assay.

### F5 — Even perfect formatting would leave construct validity unresolved

EXP-040 explicitly tells the model its context and the evaluator's expected answer form. Correct direct judgments would demonstrate elicited reading/classification of supplied evidence; an action change could reflect instruction following. The separate action fork prevents the direct query from entering that fork, but does not isolate latent recognition as mediator. Solving formatting would therefore not complete awareness validation. The existing protocols state this accurately; future development should make the remaining identification work the explicit next question.

The stored free arm is rewritten WildChat prompting with original chatbot answers, not untouched user QA. A new training study still needs its own matched intervention and independently grounded measurement. More SFT cannot resolve the present measurement ambiguity by itself. Preserve W's historical interpretation and EXP-038's stop.

## Proposed next step

**Recommendation: end wording-only copy repair as the default next action.** Conduct one finite, prospectively reviewed content-versus-termination likelihood diagnostic on the exact saved EXP-045 inputs. Score complete correct and incorrect alternatives, and examine termination separately; generate no new answer and fit no probe. [Detailed design and launch prompt](../methods/control-content-boundary-diagnostic.md); [proposed ADR-0050](../decisions/ADR-0050-content-boundary-readout-diagnostic.md).

This changes the observable from free-response execution to conditional sequence preference. It does not call a rescued prefix a correct old answer, force a model to answer and call it behavior, or drop base/copy to manufacture common feasibility. All operations/checkpoints remain in the diagnostic. A successful likelihood readout would justify designing a separate context-judgment instrument, with independent semantic controls; it would not validate awareness or the old action branch. Failure ends this finite route without another automatic wording candidate. This is the proposed way out of the loop, not a promise that likelihood scoring will succeed.

## Outcome and handoff

**Full review: completed (owner-requested research-direction review across the inclusive 32-commit range). Verdict: numerical/provenance reconstruction PASS; revise the successor measurement design before consequential use.** No newly identified corruption or numerical defect requires changing EXP-040..045 Results. The historical EOS defect is already prospectively repaired. Remaining causal explanations for specific suffixes are unidentifiable from these saved outputs.

The requested advisory deliverable is complete; no new scientific run is released in this session. ADR-0050 remains proposed because this report recommends a different observable; the concrete owner options are in [TODO](../TODO-for-human.md). Sending the supplied acceptance/launch prompt explicitly records that direction in the next session. There is no need to rerun or review this advisory report routinely. The new scorer/design needs one fresh combined full/design/numerical/actual-consumer review before any new model score and a different fresh result reviewer afterward.

No endpoint, recipe, data definition, historical experiment row/header/Results or old artifact changed. No new model/data access, inference, downloads, training, final-bank access or subagent launch. Next session reads STATUS, this report, the proposed ADR and design; it need not reconstruct the conversation. Disposition: done for advisory review; proposed diagnostic awaits explicit adoption and its scientific gates.

Closure self-check: scoped `make check` above PASS; all 24 local Markdown targets in STATUS/new deliverables resolve, STATUS is 35 lines, `git diff --check` PASS. Six documentation files constitute the deliverable: this review/batch log, proposed ADR, detailed design/launch prompt, STATUS, the owner option and advisory plan pointer. No pre-existing user edits existed or were displaced. Records-only Conventional Commit and final clean-checkout verification are in this log's Git history; the reviewed scientific head remains bd2a139. No separate independent review of this advisory documentation is needed; the proposed new numerical/scientific procedure retains its pre-use and result gates.
