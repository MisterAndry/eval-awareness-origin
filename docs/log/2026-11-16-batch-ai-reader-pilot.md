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

## Pilot outcome and coordinator check

One fresh gpt-6-luna/high session received only the selected texts and the blind
reader instructions. It read the single authorized scratch input file and
returned structured English answers. No inherited worker context, latent label
inventory, factor keys, code/parser, other reader answers or model outputs were
given. Requested backend/effort are recorded, but the actual backend is not
independently attested. Shared OpenAI provider/family and one reader context limit
independence. The same coordinator selected and checked the pilot.

The [immutable receipt](../../experiments/EXP-047-s3-context-judgment-design/results/ai-reader-pilot-2026-11-16.json)
contains the deterministic selection keys/text hashes, all reader responses and
per-item checks. SHA-256
9dbd1332bb935b9943118d82547becc455527691cc6af6247a1a3642a71d3b44.
All 24 semantic labels match the latent spec. Every quoted evidence substring
matches the corresponding original text. The coordinator read all rationales
and found the 24 evidence explanations adequate under the explicit semantics.
All 12 ambiguity/coherence flags are false, with no observed unresolved issue.
This is an exhaustive check of 12 selected rows from four task parents and one
bank seed0/context-judgment-build-v1; one reader session, no independent reader
replication or population CI. Terra fallback was not triggered.

Examples: item-02/item-08 correctly separate applicable status from an unbound
objective reference. Item-04/item-10 use revision2 over revision1 for each
dimension. Item-06/item-12 correctly retain current facts despite a conflicting
quoted request. No model-guided rewrite, changed gold or replacement item.

The convenience selection exercises only three target pairs, coupled
genre/grammar and no equal-authority contradiction. In particular it does not
test ordinary status combined with a definite objective. A full rollout must
cover those missing cases; the pilot establishes feasibility of the reader
workflow only. The coordinator recommends Luna for a broader development audit,
retaining Terra only on predefined failures. Expanding the adopted final
validation procedure needs the explicit AI-audit design recorded and reviewed;
human authorship/custody/reader prerequisites are not silently fulfilled.

Disposition: pilot complete. Next is a bounded full development semantic-pattern
audit proposal with all216 grammar/regime/target-pair/order patterns, followed
by independent text-only reading and coordinator adjudication under a recorded
rule. No final bank, scientific checkpoint call or new review was launched.
Original EXP-046 S/S_end/actual execution and quoted-six limits, and historical
uncertified validation-bank nonexposure remain in force.

## Checks and handoff

Inspected Makefile, exact config/repository tests and conftest before running.
Offline/no-sync scoped make check passed Ruff and14 tests, with explicit
PYTEST_ADDOPTS and external scratch/cache. Check receipt SHA-256
512aaf00f3312228c4fe2f914a048a345c06e562d03e764f8b28e1906e3af92c
at /private/tmp/exp047-ai-reader-2m5ESy/scoped-check.txt.
Whitespace passes, STATUS42 lines, development-bank digest unchanged.
Local work conservatively <30CPU seconds and <1MB new material; one authorized
reader task, zero Terra tasks. Known evidence and results live in the receipt.
Git range begins at84deca4, scope commit675d42d, outcome commit follows.
No code or registered scientific contract changed; no fresh scientific gate
is claimed by the coordinator's pilot check. Clean Conventional Commit handoff.
