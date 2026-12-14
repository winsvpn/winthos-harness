---
name: winthos-superset
description: Invoke superset to business intelligence dashboards. Use automatically when the task needs to business intelligence dashboards, even if superset is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# superset

Business intelligence dashboards.

## Prerequisites

Apache-2.0. Self-hosted, REST API.

Resolve the executable at run time from `~/.agents/winthos/tools/superset.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    superset

## Authorization

No special authorization beyond the user's request.

## Cautions

Self-host to keep data local.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
