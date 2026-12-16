---
name: codex-workflow
description: Use a locally installed OpenAI Codex for read-only code review, adversarial design review, diagnosis, research, or explicitly authorized repair work. Trigger when the user asks for a Codex review, adversarial review, diagnosis, research task, or Codex-assisted fix.
---

# Codex Workflow

Call the local Codex through this Plugin's `codex-local` MCP server. MiniMax Code remains responsible for understanding the request, coordinating the work, checking the evidence, and making the final decision. Treat Codex as an independent reviewer or a controlled executor, not as the primary coordinator.

## Model and provider routing

- Do not pass `model` to the `codex` tool by default. Let Codex resolve the model, provider, and reasoning effort from its local configuration (by default `~/.codex/config.toml`).
- Never reuse the MiniMax Code model name as a Codex model name. Do not automatically fill in a model that has not been verified against the active Codex provider.
- Pass `model` only when the user explicitly requests one and the active Codex provider is confirmed to support it. The bundled proxy forwards that parameter unchanged.
- When no model is requested, omit `model` and let Codex resolve its own configuration.
- Report the actual model or provider from the current run's returned information. If that information is unavailable, state that it has not been confirmed.

## Routing rules

### Standard read-only review

When the user asks to inspect current changes, find bugs, review security, or validate an implementation:

- call the Codex `codex` tool;
- explicitly require read-only behavior with no file changes and no commits;
- ask Codex to prioritize `file:line`, severity, impact, evidence, and the smallest viable fix;
- independently verify material findings before presenting them as conclusions.

### Adversarial review

When the user asks to challenge a design, uncover hidden assumptions, or inspect a high-risk change:

- call the `codex` tool;
- state that the task is an adversarial review and name the concrete risk areas;
- explicitly examine failure modes, concurrency, permissions, data loss, rollback, retries, stale state, and observability;
- keep the task read-only and do not allow Codex to modify the workspace.

### Repair or implementation work

Delegate writable work only after the user has explicitly authorized changes:

- state which files or subsystem Codex may modify and define the allowed scope;
- prohibit `git commit`, `git push`, releases, deployments, and irreversible deletion by default;
- require Codex to inspect the current state, implement the smallest coherent change, and run relevant verification;
- after the run, inspect the actual `git diff`, test output, and workspace status.

## Safety boundaries

- Do not let MiniMax Code, Codex, or another Agent write to the same files concurrently.
- Do not ask Codex to delegate back to MiniMax Code; prevent delegation loops.
- Never include API keys, login tokens, credentials, or other secrets in Codex prompts, logs, or files.
- Reviews are read-only by default. Enter a writable path only for explicit requests to fix, implement, or change code.
- Codex output is evidence to inspect, not proof by itself. Verify important claims against source code, diffs, and tests.
- For large tasks, request compact structured findings instead of copying unrelated full-file contents into the prompt.

## Result handling

After Codex returns, MiniMax Code should:

1. separate observed facts, inferences, recommendations, and unknowns;
2. inspect the cited files, line numbers, and surrounding context;
3. prioritize actionable findings by severity and impact;
4. inspect the real diff and test results if files changed;
5. tell the user what Codex did, what it did not do, and what remains unverified.
