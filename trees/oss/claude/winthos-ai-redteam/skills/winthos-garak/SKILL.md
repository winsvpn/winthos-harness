---
name: winthos-garak
description: Invoke garak to LLM vulnerability scanning for AI products. Use when the task needs to LLM vulnerability scanning for AI products and explicit target and authorization per run when the model endpoint is not local; no special authorization for a verified local endpoint is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# garak

LLM vulnerability scanning for AI products.

## Prerequisites

Apache-2.0, pip. Runs locally with transformers.

Resolve the executable at run time from `~/.agents/winthos/tools/garak.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    python -m garak --model_type <type> --model_name <name> --probes <probes>

## Authorization

Requires explicit target and authorization per run when the model endpoint is not local; no special authorization for a verified local endpoint. Refuse and ask if it is not present for this run.

## Cautions

Probe suites vary in cost and time. Start with a narrow probe set.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
