---
name: winthos-open-seo
description: Invoke open-seo to SEO audit and keyword research suite. Use when the task needs to SEO audit and keyword research suite and paid DataForSEO key or hosted plan is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# open-seo

SEO audit and keyword research suite.

## Prerequisites

MIT, Docker. MCP plus skills.

Resolve the executable at run time from `~/.agents/winthos/tools/open-seo.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    open-seo

## Authorization

Requires paid DataForSEO key or hosted plan. Refuse and ask if it is not present for this run.

## Cautions

Needs a paid data API. Use the intended upstream only and verify repository identity before installation.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
