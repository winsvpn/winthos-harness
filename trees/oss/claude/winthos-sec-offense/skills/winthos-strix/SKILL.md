---
name: winthos-strix
description: Invoke strix to autonomous penetration testing with validated findings. Use only when the user explicitly names a target and authorizes strix or autonomous penetration testing with validated findings for this run. Resolves the executable from the tool manifest and never installs implicitly.
---

# strix

Autonomous penetration testing with validated findings.

## Prerequisites

Apache-2.0, Python. Install separately, never bundled.

Resolve the executable at run time from `~/.agents/winthos/tools/strix.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    strix --target <target> <mode>

## Authorization

Requires explicit target and authorization per run. Refuse and ask if it is not present for this run.

## Cautions

Executes real exploits. Default to a sandbox or staging target.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
