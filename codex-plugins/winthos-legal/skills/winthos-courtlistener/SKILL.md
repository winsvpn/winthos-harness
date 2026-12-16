---
name: winthos-courtlistener
description: Invoke courtlistener to search US case law and dockets. Use when the task needs to search US case law and dockets and free API token is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# courtlistener

Search US case law and dockets.

## Prerequisites

AGPL-3.0 service. Set COURTLISTENER_TOKEN in the environment. PACER fees may apply.

Resolve the executable at run time from `~/.agents/winthos/tools/courtlistener.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    printf 'header = "Authorization: Token %s"\n' "$COURTLISTENER_TOKEN" | curl --config - 'https://www.courtlistener.com/api/rest/v4/search/?q=<query>'

## Authorization

Requires free API token. Refuse and ask if it is not present for this run.

## Cautions

US-centric. Research aid only, never legal advice. Keep it a separate service call, never embed AGPL code.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
