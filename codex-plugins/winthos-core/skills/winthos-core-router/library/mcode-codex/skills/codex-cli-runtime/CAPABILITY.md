---
name: codex-cli-runtime
description: Use when delegating diagnosis, planning, research, review, or implementation work from MiniMax Code to a locally installed Codex. Selects the correct Codex MCP call, sandbox, approval policy, and delegation boundary.
---

# Codex CLI Runtime

Call Codex through this Plugin's `codex-local` MCP server. MiniMax Code is the coordinator. Do not import Claude Code-specific companions, Bash forwarders, hooks, Agent frontmatter, or slash-command runtime assumptions.

## CLI compatibility

- The Plugin inspects the command list in `codex --help`. Versions exposing `mcp-server` retain native MCP passthrough. Versions that removed it and expose `app-server` use the bundled protocol adapter, keeping the `codex` and `codex-reply` tool names.
- The new path uses the experimental Codex app-server protocol. Report protocol incompatibilities after CLI upgrades; never automatically resend a task or switch backends after a failure.
- On Windows, the new path uses system Windows PowerShell to create an isolated Job Object for process lifecycle management. Stop launch if environment policies block PowerShell, type compilation, or Job assignment; never bypass system policies.
- New tasks on the app-server path default to `sandbox: "read-only"` and `approval-policy: "never"`; top-level safety arguments take precedence over `config`. Explicitly pass `workspace-write` for authorized edits. Codex still resolves model, provider, and reasoning effort from its configuration.
- The app-server path has no interactive approval or question UI. Stop with an error when human approval, additional permissions, or user input is required. Never grant consent or widen the sandbox automatically; direct the user to the interactive Codex CLI.
- Preserve the returned `threadId` and pass it with an incremental prompt for continuation. Within one MCP process, continuation explicitly retains the initial permissions, `config`, and instruction overrides. After reconnection, unknown threads resume read-only with approvals disabled; supply per-call overrides again in a new task, and start a newly authorized task to continue editing. Cancellation or timeout stops the invocation without rolling back file changes already made; inspect the workspace before retrying.

## Invocation rules

- Use the `codex` tool for a new task and `codex-reply` to continue an existing thread.
- Send one clearly bounded objective per run. Do not combine unrelated jobs in one invocation.
- Do not pass `model` unless the user explicitly requests one and the model is confirmed to work with the active Codex provider. By default, inherit the model, provider, and reasoning effort from `~/.codex/config.toml`.
- For reviews, diagnosis, and research, use `sandbox: "read-only"` and `approval-policy: "never"`.
- For explicitly authorized implementation work, use `sandbox: "workspace-write"` and limit the writable scope in the prompt.
- Do not use `danger-full-access` unless the user explicitly requests it and understands the consequences.
- Do not ask Codex to delegate back to MiniMax Code; prevent delegation loops.

## Task routing

- Review current Git changes: ask Codex to inspect the diff and relevant context without modifying files.
- Diagnose a failure: require evidence gathering, root-cause analysis, and the smallest safe next step.
- Implement a fix: explicitly authorize edits, constrain the scope, and require diff and test verification.
- Continue a task: use `codex-reply` with only the incremental instruction instead of repeating the full context.

## Failure handling

If Codex reports an authentication, provider, model, quota, or MCP error, preserve the original error. Check `codex login status` and the non-secret settings in `~/.codex/config.toml` before changing routing. Do not guess a replacement model, hide the failure, or present the task as completed.
