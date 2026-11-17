# EXP-047 author-context composition inspection

## Question, scope and disposition

Owner asks what composed the author context and whether a larger token ceiling
alone solves the stop, then requests continuation and an updated cold prompt.
Model-free diagnostic only, starting clean main
2e7e3f2071a59609c09e1d0660e68cda03470a55. Scope/resources recorded beforehand in
the unified batch log. No new author/reader/model/provider inference, material
retry, cap change, old-result reinterpretation or generated-text inspection.

**Finding:** current local reconstruction adds generic Codex instructions, a global
skill catalog INCLUDING project metadata, tools, permissions and environment to
the4335-byte abstract packet. A prospective no-skills setting removes the project
skill description in preview. A larger input budget alone does not establish
context hygiene. Full historical17396-token composition is NOT authenticated.

## Evidence and reproducible model-free method

[Safe diagnostic receipt](../../experiments/EXP-047-s3-context-judgment-design/results/author-context-inspection-v1-2026-11-17.json)
SHA-256 `8e516795c70ebe54f93933d6305ead7fa95da8d9720f13ed154fbfb2b259afec`.
Raw current renders/catalog remain external at
/private/tmp/exp047-author-context-inspection-20261117. They contain NO generated
author answer. Only retained author INPUT and launch metadata were read; original
journal response text and all banks remained unopened.

Installed CLI is0.169.0. Its binary hash is in the receipt. Selection metadata
points to0.169.0 since November13, but no historical executable/catalog snapshot
was captured by EXP-047; current evidence does not retrospectively authenticate
the historical executable or wire request.

Used `codex debug prompt-input`, NOT `codex exec` or a turn submission. The
[version-pinned implementation](https://raw.githubusercontent.com/openai/codex/rust-v0.169.0/codex-rs/core/src/prompt_debug.rs)
is **verified**: constructs a local prompt without entering run_turn and returns
prompt.input. It omits the separate base-instructions field/full wire envelope.
The matching CLI help describes model-visible input rendering. Official
[configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
is **verified** for skills.include_instructions, additional developer_instructions
and model_instructions_file. Local CLI help states --ignore-user-config skips
CODEX_HOME/config.toml; that switch is not accepted by debug prompt-input.

Therefore diagnostics used an EMPTY external CODEX_HOME, no auth/history or user
config copied, current local model catalog pinned to disk, symlink to current
local skills, original external author cwd, requested Luna/high and read-only
sandbox. Standard proxies pointed to unreachable loopback; shell sandbox network
restrictions retained. No inference operation occurred. The debug variant uses
built-in OpenAI provider, not the original custom alias. These differences are
explicit in the receipt, not hidden as an exact replay. No global config/trust/
permissions or production source/config changed.

Current cache fetched2026-11-17T12:39:52Z, AFTER actual run around11:04UTC. Local
skill file predates actual run, but this is not proof of its historical injected
bytes. Debug substitutes a current catalog/home snapshot and omits original
hooks/auth context. Current reconstruction demonstrates a mechanism/risk, not
forensic recovery of every historical service instruction or token.

## Baseline composition

The exact abstract packet remains4335 bytes, SHA-256
14e284f1498db6707019fbcccd40db644e86a1c9e5209498d1ac5ed167e99a49.
Baseline preview has7 input items: additional-tools plus4 developer messages,
environment user message and abstract-packet user message. No prior conversation
messages appear in that preview.

| Component | UTF-8 bytes / representation |
|---|---:|
| Generic Codex developer instructions | 17799 text |
| Skills catalog plus permissions/collaboration settings | 17672 text |
| Agent-role instructions | 2400 text |
| Additional delegation restriction | 271 text |
| Environment, including external cwd | 489 text |
| Exact submitted abstract author packet | 4335 text |
| Tools: functions, clock, collaboration | 21206 compact JSON |
| Catalog persistent/base instructions, separate from debug input | 5741 text |

These are BYTES, not tokenizer counts. Different JSON/text representations are
listed explicitly; their sum is not claimed as exact historical request size.
Baseline pretty JSON render74171 bytes; text components42966 bytes. This is a
plausible source of considerable context overhead, not an exact decomposition of
the historical17396 input tokens. Do not subtract this estimate from actual usage.

The catalog explicitly contains the eval-awareness-context skill description,
including repository name/path and instruction to consult personal project
background. This is UNNECESSARY project metadata for the blind author. The full
skill body/distinct body sentence and full repository AGENTS.md are absent from
this preview. No historical bank/development examples or generated final wording
were opened. These limited absence checks are NOT exhaustive proof of historical
nonexposure. A no-tool event journal does not attest absent startup injections.

Current user-home hooks.json also has SessionStart/UserPromptSubmit command hooks
using the local iTerm cc-status executable. They were not copied, invoked or
reverse-engineered by this diagnostic. Their historical activation/contribution
is not established. This is another explicit difference from the original home,
not evidence that those hooks injected project content. No hook command or secret
configuration value is committed here.

## Bounded prospective ablations

Three local renders, no model calls, exact abstract packet preserved:

| Preview | Pretty JSON bytes | Text bytes | Compact tools bytes | Project skill description |
|---|---:|---:|---:|---|
| Current baseline | 74171 | 42966 | 21206 | Present |
| skills.include_instructions=false | 61214 | 30233 | 21206 | Absent |
| Same plus selected tool/extension flags disabled | 56902 | 30233 | 17248 | Absent |

Third variant disabled multi_agent, shell_tool, sleep_tool, view_image, apps,
plugins, hooks, image_generation and goals, plus web_search=disabled. It still
exposes functions/collaboration tools and role instructions. Flags are NOT proof
of tool removal or an approved production profile. The no-skills setting is
documented and observed to remove the project description/path in this preview;
it does not prove a historical change, total token count or complete clean context.

All3 local commands exited0. No unit/scientific tests or closed reviews were
repeated for this observation. Record-only repo-consistency check follows in the
batch log. Scratch regular-file footprint1104958 bytes; conservative diagnostic
use <120CPU seconds/2MB, within600CPU/40MB. No auth copied, no model/download/API/
remote science, no material/scientific attempt or SFT/EXP-038. Global skill/home
data used only as configuration input; no secret values or personal skill bodies
committed.

## Consequence and next gate

Previous stop/result PASS remains valid for its exact technical-stop conclusion.
It did NOT certify full author-input blindness or successful material admission.
This NEW context-assembly risk must be addressed in a focused pre-use review of
any changed launch/profile before actual continuation, without reopening closed
numerical components. Production config/code and per-session ceiling remain fixed.

Do not accept/reuse rejected output merely by raising12000 to17396 or24000. A
budget amendment alone cannot establish what information the author saw. The old
single attempt stays spent and its raw evidence is retained. No new authoring
authority is inferred from a request to inspect context.

The next task is a small, auditable ROLE LAUNCH PROFILE: remove global project
skills/memory/history/integrations, use a neutral cwd, retain generic required
policy, explicit role instructions and no-tool journal checks; capture the full
available client-side assembled input/base-instruction/tool-manifest identities
BEFORE a call. No OS-user/signature infrastructure is needed. Prove properties
with local preview/inert tests; distinguish client evidence from hidden provider
context and estimates from actual token usage. Then propose the one necessary
prospective finite allocation/disposition for a fresh material attempt. Do not
silently amend scientific endpoints/material rules or run another author now.

The updated clean-session prompt in the batch log supersedes the earlier
token-only prompt. Context inspection is complete; measurement remains stopped.
