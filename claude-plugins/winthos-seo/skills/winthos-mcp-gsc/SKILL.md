---
name: winthos-mcp-gsc
description: Invoke mcp-gsc to read Google Search Console data through MCP. Use when the task needs to read Google Search Console data through MCP and Google account authorization is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# mcp-gsc

Read Google Search Console data through MCP.

## Prerequisites

MIT. Free Google OAuth.

Resolve the executable at run time from `~/.agents/winthos/tools/mcp-gsc.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    python -m mcp_gsc

## Authorization

Requires Google account authorization. Refuse and ask if it is not present for this run.

## Cautions

Reads your own Search Console property. Requires OAuth consent.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
