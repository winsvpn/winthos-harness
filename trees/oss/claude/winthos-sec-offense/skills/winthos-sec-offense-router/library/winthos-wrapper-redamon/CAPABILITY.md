---
name: winthos-redamon
description: Invoke redamon to graph-based attack surface mapping and exploitation with approval gates. Use only when the user explicitly names a target and authorizes redamon or graph-based attack surface mapping and exploitation with approval gates for this run. Resolves the executable from the tool manifest and never installs implicitly.
---

# redamon

Graph-based attack surface mapping and exploitation with approval gates.

## Prerequisites

MIT, Python. Kali sandbox. Exposes MCP in both directions.

Resolve the executable at run time from `~/.agents/winthos/tools/redamon.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    redamon --target <target>

## Authorization

Requires explicit target and authorization per run. Refuse and ask if it is not present for this run.

## Cautions

Has human approval gates; keep them enabled.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
