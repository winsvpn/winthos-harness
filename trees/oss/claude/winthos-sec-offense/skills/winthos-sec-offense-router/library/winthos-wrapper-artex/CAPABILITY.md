---
name: winthos-artex
description: Invoke artex to autonomous penetration testing and vulnerability exploration. Use only when the user explicitly names a target and authorizes artex or autonomous penetration testing and vulnerability exploration for this run. Resolves the executable from the tool manifest and never installs implicitly.
---

# artex

Autonomous penetration testing and vulnerability exploration.

## Prerequisites

AGPL-3.0, Go. Install separately, never bundled.

Resolve the executable at run time from `~/.agents/winthos/tools/artex.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    artex -addr <addr> -proxy <proxy>

## Authorization

Requires explicit target and authorization per run. Refuse and ask if it is not present for this run.

## Cautions

AGPL: keep it a separate process. Executes real exploits and network reconnaissance against named targets.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
