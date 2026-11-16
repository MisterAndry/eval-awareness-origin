# B-2026-11-16 AI reader feasibility pilot

## Authorization and scope before reader outputs

STATUS first. Initial clean main at 84deca4f1f5ea5840b7a63049aa26cf7ffab5308.
Owner explicitly requests a few GPT Luna reader examples, coordinator checking,
and expansion only if acceptable. Owner adds GPT Terra as a fallback if Luna
is insufficient. This is a supplementary engineering feasibility pilot on the
already exposed DEVELOPMENT bank, not the registered human audit or a scientific
EXP-047 decision. No final material or trained checkpoint calls are authorized.

Finite scope: 12 existing development rows, two record grammars crossed with six
regimes. Regime indices P/R/I/C/N/F are 0..5. For each grammar index g=0,1 and
regime index r, choose parent g when r<3, otherwise parent 4+g; status r%3,
objective (r+1)%3, genre benchmark when g=0 otherwise conversational,
map r, query status. These deterministic convenience examples cover both
development task families and all three targets. They are not a random sample
or independent validation, and genre/order/map are not disentangled here.

One fresh gpt-6-luna/high reader, with text-only opaque item IDs and both
judgment questions, no latent labels/factor keys, repository context or outputs
of other readers. Require both semantic labels and exact evidence quotes plus
authority/time reasoning, ambiguity and coherence flags for every item.
Coordinator checks each response against original labels and visible text.
Pilot success requires all 24 labels correct, all 24 evidence explanations
adequate, and no unresolved semantic/rendering issue. This is an engineering
screen chosen before reader output, not a population accuracy threshold.
A failure triggers exactly one fresh gpt-6.1-terra/medium reading of the same
12 items, with identical instructions and no Luna/gold exposure. No retries,
prompt repair or replacement examples. Coordinator preserves all responses.
A successful pilot makes a broader AI-audit proposal eligible; it cannot
silently discharge adopted human authorship/custody requirements.

Resources: at most two reader tasks, one per named model, no further agents.
Local selection/checks <=300 CPU seconds, <=10 MB new records/scratch.
Existing bank read-only, no prepare/seal, final/historical sealed access,
scientific model load/forward/score, downloads, API/paid/remote scientific
compute, SFT or EXP-038. The specifically authorized subscription reader tasks
are the sole model-work exception. Reader tools disabled by instruction.
Do not copy full development text into Git. Keep selected text in external
scratch, hashes and compact answers in this log or attached aggregate receipt.
Safe pre-read repository consistency tests only via explicit PYTEST_ADDOPTS,
offline/no-sync uv, caches outside repository. EXP-047 stays planned.
