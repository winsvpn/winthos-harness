---
name: winthos-godot-mcp
description: Invoke godot-mcp to drive the Godot engine headless. Use automatically when the task needs to drive the Godot engine headless, even if godot-mcp is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# godot-mcp

Drive the Godot engine headless.

## Prerequisites

MIT. Requires GODOT_PATH to reference a verified Godot executable.

Resolve the executable at run time from `~/.agents/winthos/tools/godot-mcp.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    npx @coding-solo/godot-mcp@<exact-version>

## Authorization

No special authorization beyond the user's request.

## Cautions

Use Coding-Solo/godot-mcp only; similarly named repositories are not equivalent.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
