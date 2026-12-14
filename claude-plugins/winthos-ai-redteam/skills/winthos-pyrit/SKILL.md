---
name: winthos-pyrit
description: Invoke pyrit to agentic red teaming against AI systems. Use when the task needs to agentic red teaming against AI systems and explicit target and authorization per run when the model endpoint is not local; no special authorization for a verified local endpoint is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# pyrit

Agentic red teaming against AI systems.

## Prerequisites

MIT, pip, Python 3.11+. Ollama supported for local targets.

Resolve the executable at run time from `~/.agents/winthos/tools/pyrit.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    python -m pyrit <config>

## Authorization

Requires explicit target and authorization per run when the model endpoint is not local; no special authorization for a verified local endpoint. Refuse and ask if it is not present for this run.

## Cautions

The real upstream is microsoft/PyRIT. Azure/PyRIT is an archived stub.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
