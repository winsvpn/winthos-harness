---
name: winthos-eyecite
description: Invoke eyecite to extract and resolve legal citations from text. Use automatically when the task needs to extract and resolve legal citations from text, even if eyecite is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# eyecite

Extract and resolve legal citations from text.

## Prerequisites

BSD-2-Clause, pip.

Resolve the executable at run time from `~/.agents/winthos/tools/eyecite.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    python -c 'from eyecite import get_citations'

## Authorization

No special authorization beyond the user's request.

## Cautions

US citation formats.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
