---
name: winthos-trivy
description: Invoke trivy to scan containers, filesystems, and dependencies for vulnerabilities. Use automatically when the task needs to scan containers, filesystems, and dependencies for vulnerabilities, even if trivy is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# trivy

Scan containers, filesystems, and dependencies for vulnerabilities.

## Prerequisites

brew. Supports --offline-scan with a self-hosted DB.

Resolve the executable at run time from `~/.agents/winthos/tools/trivy.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    trivy fs --format json --output <tmp> <path>

## Authorization

No special authorization beyond the user's request.

## Cautions

First run downloads a DB unless offline mode is configured.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
