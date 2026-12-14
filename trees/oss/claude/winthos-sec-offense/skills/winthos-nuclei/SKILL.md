---
name: winthos-nuclei
description: Invoke nuclei to template-based vulnerability scanning against a named target. Use only when the user explicitly names a target and authorizes nuclei or template-based vulnerability scanning against a named target for this run. Resolves the executable from the tool manifest and never installs implicitly.
---

# nuclei

Template-based vulnerability scanning against a named target.

## Prerequisites

brew, plus the templates repository.

Resolve the executable at run time from `~/.agents/winthos/tools/nuclei.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    nuclei -jsonl -o <tmp> -duc -target <target>

## Authorization

Requires explicit target and authorization per run. Refuse and ask if it is not present for this run.

## Cautions

-duc disables template auto-update. Scanning a target requires authorization for that target.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
