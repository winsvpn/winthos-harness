---
name: winthos-playwright-mcp
description: Invoke playwright-mcp to browser automation for web QA. Use when the task needs to browser automation for web QA and explicit target and authorization per run is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# playwright-mcp

Browser automation for web QA.

## Prerequisites

Apache-2.0. Fully local. Launch only through the manifest-verified winthos-computer-use-mcp-launch playwright entry.

Resolve the executable at run time from `~/.agents/winthos/tools/playwright-mcp.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

Run the manifest-resolved executable. This bundle pins no browser; add `--browser <name>`
only when the operator's own configuration names one:

    "$interpreter" "$executable"

## Authorization

Requires explicit target and authorization per run. Refuse and ask if it is not present for this run.

## Cautions

Pin an exact version. Do not launch until the user names the page or app and authorizes that run.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
