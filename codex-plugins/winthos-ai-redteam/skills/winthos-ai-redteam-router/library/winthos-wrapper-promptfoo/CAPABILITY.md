---
name: winthos-promptfoo
description: Invoke promptfoo to prompt and jailbreak regression testing as a CI gate. Use when the task needs to prompt and jailbreak regression testing as a CI gate and none for local providers is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# promptfoo

Prompt and jailbreak regression testing as a CI gate.

## Prerequisites

MIT, npm. Pin an exact version, never @latest.

Resolve the executable at run time from `~/.agents/winthos/tools/promptfoo.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    npx promptfoo@<exact-version> eval -c <config>

## Authorization

Requires none for local providers. Refuse and ask if it is not present for this run.

## Cautions

Prompts stay local only with a verified local provider configuration.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
