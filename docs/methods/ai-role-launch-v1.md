# AI role launch v1: available client-context capture

Preparation-only supplement to [ADR-0053](../decisions/ADR-0053-procedural-ai-role-separation.md).
The owner authorized model-free preparation, not a new material attempt or any
reviewer/model call. [Profile](../../configs/evals/ai-role-launch-v1.yaml),
[capture package](../../src/evalaware/blackbox/role_launch_v1.py), and thin
[CLI](../../scripts/inspect_role_launch.py) are separate from frozen v4 consumers.
There is deliberately NO inference entry point. A matching preview is not release.

## Client composition and admission

Each preparation creates a new external session, neutral cwd, application home,
CODEX_HOME, XDG roots and temp directory. No OS identity, permissions deployment,
signer or administrative trust is built. Reject repository/ancestor guidance,
project configuration, symlinks and reused session directories. A fixed child
environment excludes inherited parent-thread/config/API-key/connector variables.
Do not copy user config, skills, memory, history, hooks, plugin/MCP state or auth.
The CLI may install its own bundled system skills into the fresh application
home; these are not imported global project skills and are absent from preview.

Pin installed executable bytes/version and existing local catalog bytes. No
catalog refresh/download is part of capture. Explicitly configure the unedited
selected model's catalog `instructions_template` as `model_instructions_file`;
retain its bytes and entire model-message metadata separately. This explicit
base selection is new, not forensic proof of the old request's base field.
Keep generic policy/instructions and add a developer no-tools/no-follow-up rule.
Disable skill instructions/discovery, memory use/generation, history persistence,
hooks, plugins/apps/MCP and available optional tools. Never infer the effect of
a setting from its name alone. The actual preview below still exposes tools.

The author packet is reconstructed by the existing v4 extractor, not rewritten:
4335 bytes, SHA-256
`14e284f1498db6707019fbcccd40db644e86a1c9e5209498d1ac5ed167e99a49`.
Other material roles receive only their assigned registered packets. During this
preparation they receive inert strings, never final wording or reader results.
The local debug command uses the same explicit subscription provider alias as
the inert exec plan. Request/stream retries are zero, WebSockets off. Preview has
no auth; proxy environment points to unreachable loopback. No turn is submitted.

Before any future call retain exact packet, raw local preview, normalized preview,
all tool descriptions, configured base instructions, selected-model metadata,
catalog, profile, role config, argv/environment/cwd, stderr and every file identity.
The capture receipt is separately pinned outside the snapshot. Replay rejects
extra/changed files, symlinks, changed CLI/profile/catalog/tool/instruction bytes
or a different context pin. It remains non-admitting even when all checks pass.
The profile limits a snapshot INCLUDING its receipt to 2000000 bytes; the receipt's
`client_snapshot_bytes` counts its members before the receipt itself.

Normalization removes only top-level item IDs, numeric client create_time metadata,
the assigned cwd and assigned packet (the latter is separately retained/hashed).
Every other message field and complete tool description remains in the context
pin. Unexpected user history, assistant/tool events, missing developer prohibition,
packet substitution and declared project/skill/memory/hook markers fail. Marker
checks supplement an exact reviewed context identity; they are not an exhaustive
semantic contamination detector. Context mismatch must stop a future adapter;
capture may save it as `context-pin-mismatch`, never grant execution authority.

## Observed local preview and limits

Four frozen local previews are pinned in the
[safe aggregate receipt](../../experiments/EXP-047-s3-context-judgment-design/results/role-launch-preview-v1-2026-11-17.json).
Luna author/reader/custodian share the same normalized instruction/
tool boundary; Terra differs in its generic catalog instructions and has a separate
pin. Each preview has seven items: tool manifest, four developer messages,
environment, assigned user packet. No previous conversation, global project-skill
catalog/body, project instructions, memory or hooks appear. This statement applies
to these current client previews only; completed discovery ablations are not rerun.

Author preview text is25966 UTF-8 bytes, compact tool descriptions17248 bytes;
configured generic base17799 bytes is separately saved. Terra's configured base
is21183 bytes. These are different representations/fields, NOT additive exact wire
token counts. Snapshots are about1MB each. No model usage/CI/scientific observation
was produced. Full historical request remains unavailable.

The observed tools include functions.exec/wait/user-input and collaboration
operations. functions.exec describes generic apply_patch/MCP-resource/clock APIs;
there are no connected application manifests in this preview. Disable flags do
NOT establish an empty tool schema or make access technically impossible. Tools
remain forbidden by developer/user instructions and the unchanged visible journal
validator; any tool event stops. Generic multi-agent instructions also remain
captured. This is ADR-0053 procedural assurance with a shared UID/provider.

Verified primary sources, 2026-11-17:

- [Version-pinned prompt_debug.rs](https://raw.githubusercontent.com/openai/codex/rust-v0.169.0/codex-rs/core/src/prompt_debug.rs)
  constructs a prompt without run_turn but returns only prompt.input; it does not
  expose a full wire request or service instructions. Status: verified.
- [Version-pinned model_instructions.rs](https://raw.githubusercontent.com/openai/codex/rust-v0.169.0/codex-rs/prompts/src/model_instructions.rs)
  renders literal catalog instructions_template. Status: verified.
- [Configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
  documents explicit instruction-file replacement, developer additions, catalog
  selection, skill-instruction control and memory use/generation switches.
  Status: verified; observed preview, not documentation alone, binds this profile.

Authentication-ready exec equivalence is NOT yet established. No auth was staged
or subscription turn submitted. System/managed layers and hidden service context,
backend, actual effort, tokenizer usage, quota and deliberate bypass remain outside
these proofs. The pinned configured base is available client evidence, not a claim
that debug exposed every outbound field. Do not subtract estimated overhead from
reported input or infer blindness retrospectively from an empty tool-use journal.

## Reproduce model-free preparation

Use an unused session under the profile's external scratch root, installed pinned
executable and the retained catalog (also copied into each frozen snapshot):

```sh
uv run --offline --no-sync python scripts/inspect_role_launch.py \
  --profile configs/evals/ai-role-launch-v1.yaml \
  --executable ~/.local/bin/codex \
  --catalog /private/tmp/ai-role-launch-v1-20261117/author-frozen-001/catalog.json \
  --session /private/tmp/ai-role-launch-v1-20261117/author-new-local-preview
```

Set external UV/Ruff/temp/test caches and disable bytecode as in the batch log.
This command never calls exec. Do not run a saved exec plan manually.

## Required prospective bridge and review

[ADR-0054](../decisions/ADR-0054-clean-role-context-and-material-allocation.md)
is PROPOSED. After explicit owner authorization, finish the separate reviewed
adapter/release bindings and caller/custody paths; preserve every historical v4
file and stop. Stage only subscription authentication in fresh application homes,
without copying personal config/history; never commit/hash credentials into public
evidence. Recapture the auth-ready actual preview with unchanged explicit settings
before inference; retain both preparation and auth-ready evidence. Any new message,
tool, profile/catalog/base change requires focused same-reviewer changed-risk review.
Record the preview/exec differences (auth and offline proxy removal) explicitly;
do not claim wire equivalence where the CLI cannot expose it.

ONE fresh OpenAI Sol/high independent pre-use review must cover this exact changed
context boundary, generic-instruction replacement choice, residual tools, launch
adapter, snapshot/authorization/attempt bindings and token/byte enforcement BEFORE
new material use. Give only scoped repository evidence, no worker history/personal
memory/rejected answer/banks. Reviewer uses scoped read-only verification tools;
it is not a blind material role. Worker pauses writes; same reviewer repairs only.
Capture the reviewers' available client instructions/messages/tool descriptions
before their first call too, without inherited global context. Their explicit
scoped repository packet is intentional; a fresh-context label alone is insufficient.
Do not repeat unchanged numerical/scientific gates. Later a DIFFERENT fresh result
reviewer closes the actual remaining batch or its first stop. Neither review runs
under the present preparation-only instruction.
