---
name: winthos-yfinance
description: Invoke yfinance to fetch market data without an API key. Use automatically when the task needs to fetch market data without an API key, even if yfinance is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# yfinance

Fetch market data without an API key.

## Prerequisites

Apache-2.0, pip.

Resolve the executable at run time from `~/.agents/winthos/tools/yfinance.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    python -c 'import yfinance'

## Authorization

No special authorization beyond the user's request.

## Cautions

Unofficial Yahoo endpoint, rate-limited. Do not treat as a licensed data feed.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
