---
name: winthos-mobile-mcp
description: Invoke mobile-mcp to drive iOS and Android devices for mobile QA. Use when the task needs to drive iOS and Android devices for mobile QA and none for local devices is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# mobile-mcp

Drive iOS and Android devices for mobile QA.

## Prerequisites

Apache-2.0. No cloud, no key.

Resolve the executable at run time from `~/.agents/winthos/tools/mobile-mcp.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    npx @mobilenext/mobile-mcp@<exact-version>

## Authorization

Requires none for local devices. Refuse and ask if it is not present for this run.

## Cautions

Fills the agent-driving gap for mobile store submission QA.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
