# Agent workflow and review handoff

Start in the checkout. Read [AGENTS.md](../../AGENTS.md) explicitly if your
client does not load it. For an assigned review, use the checkout's
[review-step skill](../../.agents/skills/review-step/SKILL.md) by name or read
that file directly if skill discovery is unavailable.

## One assignment for either route

> Act as the independent reviewer. Follow `AGENTS.md` and
> `.agents/skills/review-step/SKILL.md`. Review <gate> at <full base and head
> hashes> in <checkout>. Use <permitted evidence and resources>. Your access is
> <read-only or explicit write assignment>. Prior coverage is <none or exact
> review and changed risks>. Worker identity is <model, family, provider or
> unknown>. Return the verdict and review record for that head.

Give the reviewer only the assignment and permitted evidence, with no inherited
worker conversation or personal memory. Use the harness's fresh-session feature
with the assigned permissions. The coordinator receives the verdict, files a
read-only review, and sends material findings to the worker. The targeted
re-review covers the exact successor head, changed risks and affected
dependencies. An earlier verdict remains evidence only for its recorded scope.

If delegation cannot meet those conditions, the coordinator records the scoped
assignment in the batch log. The owner opens a fresh standalone session with an
eligible client, uses the same assignment, and returns the verdict to the
coordinator for the same handoff. The gate remains pending until independent
review is complete. A worker self-check cannot release it. Model and effort
choices depend on the available client and budget. The reviewer reports actual
identities, including unknowns, rather than inferring them from the launch label.

## Discovery and launch notes

- **Codex.** Root `AGENTS.md` and `.agents/skills/` use native discovery.
  Invoke `$review-step` explicitly. The existing `agents/openai.yaml` supplies
  UI metadata and disables implicit invocation in Codex. Delegate to a fresh
  subagent with history inheritance disabled when the launcher supports it.
  Codex subagents inherit the parent sandbox. For a separate read-only
  session, use a new `codex exec --sandbox read-only -c memories.use_memories=false`
  with the scoped assignment. Use the verdict returned by that session.
  [Instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
  · [Skills](https://learn.chatgpt.com/docs/build-skills)
  · [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
  · [CLI](https://learn.chatgpt.com/docs/non-interactive-mode)
  · [Memory settings](https://learn.chatgpt.com/docs/customization/memories)
- **Google clients.** Current Antigravity documentation describes native
  discovery of both paths in the App and CLI, explicit `/review-step`
  invocation and subagents without inherited conversation history. Gemini CLI
  documents `.agents/skills/` as an alias and defaults to `GEMINI.md` for
  instructions. Tell it to read `AGENTS.md` or select that filename in
  `context.fileName` in your own client settings. Check that the resolved skill
  is the one from this checkout. These discovery paths require no Google
  configuration in the repository.
  [Antigravity discovery](https://antigravity.google/docs/customization-discovery/)
  · [Skills](https://antigravity.google/docs/skills/)
  · [Subagents](https://antigravity.google/docs/subagents/)
  · [Gemini CLI context](https://geminicli.com/docs/cli/gemini-md/)
  · [Skills](https://geminicli.com/docs/cli/using-agent-skills/)
