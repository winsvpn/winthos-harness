---
name: winthos-beancount
description: Invoke beancount to plain-text double-entry ledger and querying. Use automatically when the task needs to plain-text double-entry ledger and querying, even if beancount is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# beancount

Plain-text double-entry ledger and querying.

## Prerequisites

GPL-2.0, pip. Fava provides a web UI.

Resolve the executable at run time from `~/.agents/winthos/tools/beancount.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    bean-query <ledger> <query>

## Authorization

No special authorization beyond the user's request.

## Cautions

Driving it as an external process is safe. Do not link GPL code into a proprietary product.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
