---
name: winthos-openbb
description: Invoke openbb to market research and financial data analysis. Use when the task needs to market research and financial data analysis and none for free data; vendor keys for others is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# openbb

Market research and financial data analysis.

## Prerequisites

Apache-2.0 per its LICENSE file. Upstream OpenBB-finance/OpenBB redirects to openbq-org/OpenBB, a genuine rename verified by creation date.

Resolve the executable at run time from `~/.agents/winthos/tools/openbb.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    openbb

## Authorization

Requires none for free data; vendor keys for others. Refuse and ask if it is not present for this run.

## Cautions

Research only. Places no orders.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
