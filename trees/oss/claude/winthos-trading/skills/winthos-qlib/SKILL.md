---
name: winthos-qlib
description: Invoke qlib to quantitative research and backtesting. Use automatically when the task needs to quantitative research and backtesting, even if qlib is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# qlib

Quantitative research and backtesting.

## Prerequisites

MIT, pip.

Resolve the executable at run time from `~/.agents/winthos/tools/qlib.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    qrun <config>

## Authorization

No special authorization beyond the user's request.

## Cautions

Research and backtest only. No live order routing.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
