---
name: winthos-shannon
description: Invoke shannon to web application and API exploitation with browser validation. Use only when the user explicitly names a target and authorizes shannon or web application and API exploitation with browser validation for this run. Resolves the executable from the tool manifest and never installs implicitly.
---

# shannon

Web application and API exploitation with browser validation.

## Prerequisites

AGPL-3.0, TypeScript. Separate executable, never copied into a bundle.

Resolve the executable at run time from `~/.agents/winthos/tools/shannon.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    shannon --target <target>

## Authorization

Requires explicit target and authorization per run. Refuse and ask if it is not present for this run.

## Cautions

AGPL: keep it a separate process. Do not link or embed it in a proprietary product.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
