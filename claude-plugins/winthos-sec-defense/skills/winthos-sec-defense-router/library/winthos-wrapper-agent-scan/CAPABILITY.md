---
name: winthos-agent-scan
description: Invoke agent-scan to audit MCP servers and agent skills for security issues. Use when the task needs to audit MCP servers and agent skills for security issues and none for local synthetic audit is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# agent-scan

Audit MCP servers and agent skills for security issues.

## Prerequisites

Python with uvx, or a separately installed binary release. Pin an exact package version. No npm package.

Resolve the executable at run time from `~/.agents/winthos/tools/agent-scan.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    uvx agent-scan@<exact-version> <path>

## Authorization

Requires none for local synthetic audit. Refuse and ask if it is not present for this run.

## Cautions

It EXECUTES MCP commands. Run bundle self-audits only against synthetic declarations in isolation, without user config, credentials, or private mounts. Verify whether it uploads data before any real run.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
