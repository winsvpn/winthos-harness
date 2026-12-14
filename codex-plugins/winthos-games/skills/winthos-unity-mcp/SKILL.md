---
name: winthos-unity-mcp
description: Invoke unity-mcp to drive the Unity editor. Use automatically when the task needs to drive the Unity editor, even if unity-mcp is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# unity-mcp

Drive the Unity editor.

## Prerequisites

MIT. Install Unity Hub and Unity separately and verify the editor is runnable.

Resolve the executable at run time from `~/.agents/winthos/tools/unity-mcp.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    Unity MCP bridge via the CoplayDev/unity-mcp package

## Authorization

No special authorization beyond the user's request.

## Cautions

justinpbarnett/unity-mcp redirects to CoplayDev/unity-mcp, the same repo.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
