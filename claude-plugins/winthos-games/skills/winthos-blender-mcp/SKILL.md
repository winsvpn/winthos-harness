---
name: winthos-blender-mcp
description: Invoke blender-mcp to drive Blender for modeling, animation, and rendering. Use automatically when the task needs to drive Blender for modeling, animation, and rendering, even if blender-mcp is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# blender-mcp

Drive Blender for modeling, animation, and rendering.

## Prerequisites

GPL-3.0-or-later. Install Blender separately and verify it is runnable. The package was renamed from blender-mcp to mcp-for-blender.

Resolve the executable at run time from `~/.agents/winthos/tools/blender-mcp.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    uvx mcp-for-blender@<exact-version>

## Authorization

No special authorization beyond the user's request.

## Cautions

Blender is GPL but its output assets carry no GPL obligation.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
