---
name: codex-result-handling
description: Use after MiniMax Code receives a Codex result. Preserves evidence boundaries, orders findings by severity, verifies citations against the workspace, and prevents unapproved automatic fixes.
---

# Codex Result Handling

After receiving Codex output:

- Preserve any useful verdict, summary, findings, and next-step structure.
- Order review findings by severity and present reproducible, actionable issues first.
- Preserve cited file paths and line numbers, then verify them against the actual source context.
- Clearly distinguish observed facts, inferences, uncertainty, recommendations, and follow-up questions.
- When no issue is found, say so directly and briefly state the residual risk or unverified areas.
- If Codex modified files, state that clearly and list the files actually touched according to the workspace diff.
- If Codex failed to start, returned incomplete output, or produced malformed output, do not fabricate a substitute result. Report the most useful original error and stop.
- If Codex requires authentication or setup, direct the user to check `codex login status`; do not invent an authentication flow.

## Hard boundary after review

After presenting review findings, stop. Do not modify code automatically. The user must explicitly select which specific findings to fix before any file is changed, even when the fix appears obvious.

## Authorized modification work

When the user has already authorized a repair:

1. compare the Codex report with the actual diff and source context;
2. confirm that every touched file is within the authorized scope;
3. run verification relevant to the changes;
4. report the modifications, verification evidence, residual risk, and anything left unverified.
