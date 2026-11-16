# EXP-047 protected-host v3: technical-stop and provisioning packet

This versioned supplement leaves every v1/v2 pin and Result unchanged. It is a
concrete administrator handoff and a non-admitting host diagnostic, not a final
generator, transport service, AI receipt/caller amendment or execution release.
The [completion batch](../log/2026-11-17-batch-exp047-measurement-completion.md)
contains the owner's conditional authority and observed privilege failure.

## The blocking capability

An administrator-operated protected custody/execution substrate must be supplied
outside worker control. Current worker cannot obtain root noninteractively.
The fixed execution tree and allowed-signers anchor do not exist. Permission
approval for a command does not authenticate a signer or supply a sudo password.
Worker-created keys, chmod700 under its own UID, a second LLM context, sandbox
claims or synthetic receipts cannot fill this gap. No final material exists.

The diagnostic (`scripts/inspect_context_judgment_host.py`) reads only filesystem
metadata for the existing fixed trust/runtime paths and their ancestors. It emits
only `technical-stop` or `protected-admission-still-required`; neither output
admits science. A missing, inaccessible, symlinked, writable or non-root-owned
ancestor is insufficient. Even good metadata proves no signature authenticity,
cross-principal denial, fresh model session or absence of content exposure.
It never imports a trained loader, opens key contents/banks or calls sudo.

## Reviewable administrative transaction

These are requirements for ONE administrative deployment, not commands already
executed or authorization to replace the research protocol. No private key is
generated or transferred by this worker. No home/cache is silently copied.

| Object | Required owner/access and purpose |
|---|---|
| `/private/etc/evalaware` | root:wheel0755, immutable to worker and role users |
| `/private/etc/evalaware/exp047.allowed_signers` | root:wheel0644, public SSH keys independently authenticated by administrator |
| `/private/etc/evalaware/exp047-runtime` | root:wheel0755, protected interpreter/stdlib/site-packages and reviewed checkout; no writable ancestors/symlinks |
| Runtime `checkout` | reviewed Git tree and exact pinned configs/receipts; actual files match Git blobs; data/output mounts separately bounded |
| Custody store outside checkout | administrator-owned0700 root directory, exclusive custodian service identity access; worker and all model roles denied enumeration/read/write |
| Per-launch packet stores | root-managed parents; each role gets only its assigned read-only packet, a disjoint write-once response target and empty private ephemeral home/cache/history |
| Attempts, transport and seal ledger | service-owned, append-only durable one-shot state; neither worker nor model roles can edit/reset/replay it |

The administrator selects non-overlapping unused OS user/group IDs for author,
custodian service, custodian semantic assistant, reader0, reader1, Terra and
measured executor. Distinct model contexts alone are insufficient. Do not infer
that two processes with the same UID are isolated. Separate fresh launch contexts
per registered session retain the v2 allocation/caps. The service must not expose
its signing key or general file tools to the semantic assistant. Measured final
executor receives the sealed bank only for final; development never mounts it.

Externally authenticate public keys for existing `exp047-owner`,
`exp047-reviewer`, `exp047-custodian` and v2 `exp047-ai-custodian-v2` principals.
Use the existing `evalaware-exp047-v1` SSH namespace. The v1 custodian principal
remains historical; its receipt cannot certify AI substitution. Private keys stay
in administrator/service custody, unavailable to worker/LLMs. Provisioning creates
no release signature: signing a truthful reviewed release is a separate event.
An owner chat instruction is conditional authority, not a fabricated SSH receipt.

Install a self-contained protected Python/runtime from existing local files only;
no downloads, package installation from network or runtime substitution. Respect
the existing protected `-I -S -B` bootstrap, exact sys.path/module-origin/runtime
digests and external hard deadline. A regular venv with interpreter symlinks or
writable editable-install imports fails. First inventory exact local source and
installed-runtime bytes/sizes, storage peak and package identities; none has been
measured for this deployment. If no eligible local runtime can be provisioned,
record that failure without a download. Do not recursively chmod/chown the owner's
home/repository/cache, alter sudoers, disable sandbox controls or delete files.

This packet deliberately has no privileged auto-installer: actual account IDs,
locally eligible runtime inventory and externally authenticated public keys are
unavailable. An installer inventing these inputs would not be concrete deployment.
An administrator must supply this substrate and its reviewed immutable deployment
manifest; the authorized worker then verifies actual access, without reading final
content, and completes remaining integration in the same measurement batch.

## Required access and launch evidence, before authoring

Service launch uses a minimal allowlisted environment, closes all inherited FDs
except explicit packet/response channels, deny-by-default filesystem mounts and
network restricted to the approved subscription transport broker. No repository,
home, shared cache, other role storage, unrestricted shell/file tool, response or
process-inspection capability reaches author/readers. Separate credentials/session
state must not share conversation history. The broker exposes only exact approved
packet bytes and raw response bytes, measured input/output tokens, model/effort
and honest backend attestation. It cannot serve as an arbitrary file/network tool.
The presently available collaboration agents share this workspace and are NOT
that broker or custody boundary. Do not launch final roles through them.

Before any author call, run harmless canary probes as EACH actual launch principal:
own packet readable; own response creatable once; sibling/custody/development paths
cannot be listed/read/written; traversal, symlink target, inherited-FD, shared-home/
cache/history and process-inspection escape fail. Test network and tool denials as
well. Store exact commands, identities, environment, mount/ACL policy, return codes
and canary hashes in protected administrator evidence. Do not return final content
in diagnostics. Sign/hash this access matrix and immutable launch policy into v2
custody_proof, independently verify the signer's authority and repeat if deployment
or policy changes. A self-declared boolean is not a probe result.

## Dependent integration still required

No part of this packet claims these tasks complete. Their truthful end-to-end
implementation depends on the actual service/transport/runtime above; no further
scientific owner choice is needed once it exists. Preserve the user's one-batch
authority and finite counts rather than ask for a succession of small releases.

1. Commit protected final generator/independent text parser/task solver with
   abstract-only author attachment, exact packet schema, full-factor checks,
   disjointness and evidence-sufficiency audit. Use inert synthetic text while
   building. The worker must never instantiate/receive actual final wording.
2. Implement protected raw-packet transport, token accounting, one-use ledger and
   caller amendment as versioned additions. A pre-development signed seal contains
   actual audit/seal events only. An administrator service records actual first
   development access AFTER sealing; only then may the complete v2 receipt carry
   `development_first_ns`. Never insert a predicted timestamp into the old consumer
   to get its PASS before development. Final admission replays that event chain.
3. Check substantive positive and access/packet/signature/hash/coverage/order/reuse
   refusals, then one combined fresh Sol/high pre-use review of all new integration.
   The current stop-package review cannot approve code that does not yet exist.
4. After actual isolation and pre-use PASS, execute v2 author/custodian/readers and
   only its Terra fallback, with exact allocation/caps/no-retry/zero-unresolved
   conditions. Seal before development access. Retain protected raw evidence.
5. Existing resource smoke, full dry paths, forecasts and signed guards precede
   development. Development failure ends the route; pass freezes one candidate
   for one conditional final. A different fresh result reviewer closes that path.

The original full integration pre-use reviewer may be the same context that
checks this stop package if still available, scoped to new risks. A result reviewer
must remain distinct. The technical stop consumes zero scientific/author/reader
attempts and changes no thresholds, parents, endpoint, recipe or final definition.
