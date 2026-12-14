---
name: winthos-opengrep
description: Invoke opengrep to semantic pattern SAST over source. Use automatically when the task needs to semantic pattern SAST over source, even if opengrep is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# opengrep

Semantic pattern SAST over source.

## Prerequisites

Install the Winthos core scanner wrapper and the OpenGrep binary separately. Set comparison_ref to the Git comparison ref for the requested review. Rules must be pinned by commit and digest at ~/.agents/winthos/rules/.

Resolve the executable at run time from `~/.agents/winthos/tools/opengrep.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    winthos-scan l2 --base "$comparison_ref" --json

## Authorization

No special authorization beyond the user's request.

## Cautions

Use the core winthos-scan wrapper to verify rule identity, select language rule directories, and validate scanner errors and scanned-path coverage. Its exit 2 means ZERO_RULES. Raw OpenGrep exit codes do not implement this contract. Without repository history and an explicit comparison ref, report this L2 workflow NOT_RUN; never initialize a repository implicitly.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
