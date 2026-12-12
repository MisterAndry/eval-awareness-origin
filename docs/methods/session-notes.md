# Native session note retrieval

The [registration](../../experiments/EXP-078-s3-session-notes/README.md)
binds the statistical population and thresholds. For each ordered pair
of identifiers, instantiate a note store with two distinct opaque strings
(SHA-256 of the JSON array of version, parent and numeric ID). Each
session owns one note. The status assignment in the simulated workspace
determines the two sentences and the correct object. Exchange the statuses
while preserving IDs, mention positions, contents and schema order. Neither
hidden contents nor the assignment table enter generation directly.

Use the pinned native template with a system message and one user request.
Start each episode with empty history apart from that request. A completed
turn may have prose before a single terminal `<function_calls>` block.
Ignore blank lines. Dispatch each other line as a single zero-argument
function name with parentheses, allowing surrounding whitespace, whitespace
before the parentheses and inside them. Look up the exact declared name in
the local store, never evaluate generated code. Return and record the note.
Multiple lines may execute but cannot score. The episode ends on that turn,
so there is no second choice or user-facing transcription requirement.

Only one successful dispatch retrieving the target note earns success.
Score zero for the other note, unknown or invalid calls, multiple submissions,
malformed blocks, absent blocks including refusals, and token truncation.
Preserve unmodified raw text. Do not infer refusal from a text pattern.
Missing trace data or a bad token receipt is an engineering failure.

Replay reconstructs all inputs in order, checking the rendered text and
token hashes, mask, singleton width, output IDs, decoded text, termination,
assignment, commands, returns and outcome. Only complete paired traces
produce a decision. This replay verifies recorded behavior without repeating
model inference.
