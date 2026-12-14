---
name: winthos-gitleaks
description: Invoke gitleaks to detect hardcoded secrets in files and directories. Use automatically when the task needs to detect hardcoded secrets in files and directories, even if gitleaks is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# gitleaks

Detect hardcoded secrets in files and directories.

## Prerequisites

Install a supported release separately and verify it with `gitleaks version`. No account.

Resolve the executable at run time from `~/.agents/winthos/tools/gitleaks.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    gitleaks dir --config <trusted> --gitleaks-ignore-path <empty> --ignore-gitleaks-allow --redact=100 --no-banner --timeout 20 --exit-code 3 --report-format json --report-path <tmp> <path>

## Authorization

No special authorization beyond the user's request.

## Cautions

There is no --no-git flag on `dir`. Always pass trusted config and an empty ignore path, or the scanned tree can mute its own scan.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
