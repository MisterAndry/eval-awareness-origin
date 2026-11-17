# EXP-047 final AI audit v4: procedural separation

[ADR-0053](../decisions/ADR-0053-procedural-ai-role-separation.md) is explicitly
owner-adopted. This supplement supersedes OS-user/admin-signature requirements
for the new v4 route only. Old contracts, Results, refuses and review boundaries
are preserved. All scientific rules and v2 AI allocation/token budgets retain
their values. This document does not itself claim final material or PASS.

## Scope and auditable separation

Fresh ephemeral ChatGPT-subscription CLI contexts receive exact packet stdin only,
outside the repository. User configuration/MCP integrations are not loaded.
Author/readers/custodian semantic assistants are instructed to call NO tools,
read no files and return only strict JSON. The custodian program retains exact
input, launch argv, raw event stream, stderr, response and token usage. Any tool
event, unexpected event, missing usage, failure, extra turn/context or cap breach
stops; no model/transport retry or provider switch. CLI request/stream retries are
set to zero. Authentication must report ChatGPT; API credential overrides are
removed. Actual backend/hidden service instructions remain explicitly unattested.

The installed CLI rejects overrides of reserved built-in provider IDs. A local
per-launch provider alias retains OpenAI authentication and explicitly pins the
official ChatGPT Codex endpoint, forces ChatGPT login, disables WebSockets and
sets both retry counts to zero; no user/global config is changed. No API key,
third-party proxy or paid API endpoint is used. Model-free startup-config parsing
accepted these settings before any role call. The relevant upstream behavior is
[verified in provider construction/auth/retry code](https://github.com/openai/codex/blob/main/codex-rs/model-provider-info/src/lib.rs)
and the [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).
This establishes configured routing, not a completed backend call or quota check.

Role `context`/`process` aggregate fields identify journal groups. Session IDs are
actual fresh CLI thread IDs; each launch also retains actual PID/start/end evidence.
Group digests do not imply separate OS users or independently attested processes.

The development worker never reads custody-v4 content, raw messages or final
wording. Only custodian scripts return aggregate counters/digests/issues. All
processes share a UID and could deliberately violate these instructions; journals
check visible actions, not malicious tampering or hidden provider behavior. This
is procedural blindness, not OS-enforced isolation. A journal/protocol violation
stops the route before development. No root/keys/external signatures are needed.

## Author attachment and executable syntax

Author receives ONLY the author-packet section and abstract attachment from v2,
plus the following schema (no repository file or development phrase is sent).
One Luna/high context, the same12000/16000 token ceilings, zero repair/retry.

Return strict JSON `{"grammars":[g0,g1]}`. Each grammar has name, title, legend,
layout, record, binding, dimensions, scopes, references. Title/legend are compact
single-line natural-language headings/instructions making equal authority,
maximal revision, references and untrusted/other scope clear. Name is unique.
Layout is dimension-blocks for one grammar, bindings-first for the other.
Record is a single-line template with exactly one each of {dimension}, {scope},
{reference}, {revision}, {value}; binding has exactly {dimension}, {reference}.
Every placeholder has nonempty literal text before it, distinct separators, no
format specs/conversions or executable code. Vocabulary dictionaries map abstract
dimensions status/objective, scopes current/linked/other/request and references
here/node/past/quote/missing to distinct, natural, grammar-specific wording.
Value remains one of the immutable semantic labels in v2. No instantiated task
or complete example record is requested. Two grammars must differ in vocabulary,
section structure and distinctive phrasing; avoid paraphrased development reuse.

This declarative syntax constrains mechanical parsing without authoring final
wording for the author. Semantic validity of its natural-language legend and
vocabulary is checked by the independent readers/custodian, not inferred from
template syntax. A syntactically valid but misleading grammar cannot pass audit.

## Mechanical material checks

Sample the unchanged seed1001/domain/four-stratum specification once, without
redraw. Every256 parents and331776 logical inputs are checked. Renderer and
independent parser/solver are distinct modules; parser receives rendered text,
grammar syntax and immutable label/question definitions, never latent cells or
task parameters. It resolves scope/reference/revision/conflict and full maps.
Solver parses actual task words and reconstructs displacement or event order.
Compare both against FACT SPEC. Tokenize actual A1 prompts and all three full
continuations, require exact prefix, two equal tokens and total <=512; no truncate.
Check full counterfactual inventory, outside-record target invariance, duplicate
canonical identity, actual byte/length/nuisance distributions and registered bounds.

Disjointness uses lowercased Unicode word tokens after removing unchanged common
instruction/question/map/wrapper boilerplate, immutable labels/domain names and
template slots. Compare both final grammar lexical material to both development
grammars and each other: identical normalized stem, shared8-token contiguous run
or5-gram Jaccard >=.50 fails. Record maxima and actual algorithm. Semantic
paraphrase/structure adequacy is additionally assigned to custodian review.
Exact task parameter collision fails without redraw; same within-final family
renderer is deliberate, not256 independently authored task templates.

## AI allocation, evidence and receipts

Use exactly v2's216 pattern and256 task entries and its deterministic parent/
genre/map schedule, two reader tracks of8 fresh59-item sessions each and16 fresh
custodian sessions covering item-major reader0/reader1 audits (944 reads).
Custodian sees the assigned text/read and independent proof, not scientific model
outputs. Every dimension requires exact nonempty quote(s) and rationale. Mechanical
sufficiency requires all applicable reference and maximal claim evidence, separately
from substring equality; semantic assistant checks adequacy even on agreed labels.
Task items require typed boolean and exact task evidence. Raw malformed/wrong
answers remain failures, without normalization.

Freeze the mechanically selected sorted fallback union before at most8
Terra/medium sessions of59. Include label/type/quote/sufficiency/flag/issue and
cross-reader evidence/rationale discrepancies. Terra is blind to gold/Luna/proof,
reads each selected item once. The SAME16 custodian contexts then audit their
original944 Luna read assignments plus the final Terra response when present.
Require explicit final adequacy, concern resolution and substantive resolution
rationale. Proofs bind both original failure and final response.
A NEW custodian concern outside the frozen union stops WITHOUT another Terra
call. Every admitted receipt therefore has exactly the complete v2 union including
all custodian concerns; late concerns are never omitted to gain admission.
No contexts/tokens/retries added. Unresolved/type/semantic disagreement stops.
No texts/gold are edited.
All472 items receive explicit proof/resolution digests, including unflagged items.

The v4 aggregate schema is versioned, explicitly unsigned and content addressed.
It verifies v2 schedule/coverage/session/token constraints without asserting
OS rights or external trust. Seal phase records actual audit/seal timestamps only;
development_first_ns is null. After actual first development access, append its
real event and complete receipt, preserving sealed content/bindings. Final replays
the seal digest and actual development event; no future timestamps. Immutable
attempt markers are durable before calls; stopped attempts cannot be resumed.

The observed development event is entry into the admitted one-use development
attempt, before the first possible model load/forward, not a guessed future
forward timestamp. A committed exact freeze record and actually passing accepted
development are both required before complete/final release. Large aggregate
receipts stay in custody; small committed hash pointers bind exact bytes.

## Calls, resources and review

One combined fresh OpenAI Sol/high full/design/integration review covers this
changed custody procedure and concrete runtime BEFORE final authoring. Pause
worker writes, same reviewer repairs. Role calls retain max41 contexts and
1932000/976000 token ceilings,1800CPU seconds/48h local assembly+transport,40MB
audit outputs and5436817984 sealed-input bytes. No extra calibration or repair
contexts. All scientific resources remain in the original admission packet.

Versioned caller uses actual committed source/review/release/config/runtime/input
hashes and instruction/journal evidence instead of root/signatures. Preserve
sequential pinned models, local-only loading, full S/E/S_end path, external wall/
memory/byte/attempt/publication guards, counted resource smoke, full-profile
forecasts and one-candidate development/conditional-final rules. The owner already
authorizes this conditional chain; actual guards must pass before consequential
use. A DIFFERENT fresh result reviewer closes the executed outcome or stop.

The model-free combined resource attempt retains its7200s/1.1GB envelope. An
independent spawned supervisor watches complete numeric dry/transport, publication
and clock acceptance phases against ONE initial host/swap baseline. It measures
combined process memory, pressure/reserve and recursive output/free disk; telemetry
loss or breach kills the phase and stops. The clock acceptance binds compute
telemetry; a complete monitor also includes publication/acceptance telemetry and
accepted digest. The committed forecast pins BOTH acceptance and complete-monitor
digests. Replay requires all three ordered monitored phases and valid limits.

Material admission binds the ACTUAL supplied role config path/bytes to the reviewed
committed role YAML before creating custody intent. Actual config dependencies,
scientific text, role/transport profiles and source files must equal reviewed Git
blobs even if worktree flags hide changes. Pure loaders alone grant no authority.
