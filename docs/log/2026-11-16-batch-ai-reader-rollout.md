# B-2026-11-16 AI audit rollout

## Owner direction and finite scope before reader outputs

STATUS first. Initial clean main at 10e2ef613782979b85b849f09c8d2f116cd8a6f8.
Owner explicitly delegates all previously human audit work to GPT Luna after
the successful pilot and accepts no human participation. Record this new
direction in ADR-0052. The worker carries out the complete available development
semantic audit and specifies separate AI author/custodian/reader roles for a
future final gate. No actual final text, bank or score is produced before the
changed final procedure's independent pre-use review.

Read-only existing development bank, context-judgment-build-v1, seed0. Select
exactly216 representatives of grammar2 ×regime6 ×status3 ×objective3 ×order2.
For grammar index g, regime index r, targets s/o and parity p, parent is
2*((r+s+o+p)%4)+g, genre conversational when (r+s+o+p)%2 otherwise benchmark,
map=p, query=status. This covers all eight development task parents. Every
rendering requests both semantic judgments and a task-coherence check.
All code maps and variants outside representatives retain the existing
exhaustive mechanical audit, not a claim of fresh LLM reading.

Two independent blind reads of every representative, each split into six
fixed36-item batches. Exactly12 fresh gpt-6-luna/high reader contexts, no
inherited conversation, labels, parser/code, factor keys, or other answers.
Three concurrent read-only reader tasks maximum; coordinator sole repo writer.
Readers may read only assigned external input and write only assigned external
response. Each output has both labels, exact supporting text excerpts, brief
authority/reference/revision rationale, ambiguity, coherence and issue flags.
Also verify embedded task phrasing and concrete answer from text as a separate
auxiliary check, never as status/objective gold.

Coordinator checks the complete label inventory and evidence substrings,
independent-reader agreement, reported semantic issues and all8 task parents.
Any disagreement or flagged issue is retained and blocks an audit pass until
explicit adjudication. No wording/gold changes, exclusions or reruns to pass.
Conditional Terra fallback remains available only after a recorded weak Luna
outcome, at most two fresh gpt-6.1-terra/medium tasks for flagged batches.
Finite engineering screen passes only with all432 dual-dimension readings
correct (864 labels), adequate evidence for all, all8 parents coherent and
zero unresolved disagreements. No population CI or awareness decision follows.

Resources: <=600 local CPU seconds/20MB new records+scratch, at most12 Luna
and2 conditional Terra reader tasks. No further delegation. No new external
API/paid science, checkpoint calls, downloads, historical sealed inputs,
prepare/seal, final material, SFT or EXP-038. Specifically authorized
subscription AI reading is the model-work exception. Preserve all frozen
Results and build/code bindings. Safe inspected config/repository checks only
via PYTEST_ADDOPTS, offline/no-sync uv, external caches. Scope and instructions
freeze before the first full reader task. Store selected text externally and
source keys/digests plus all outputs in small immutable result receipts.
