---
name: winthos-airtest
description: Invoke airtest to image-based and UI-tree driven game playtesting. Use when the task needs to image-based and UI-tree driven game playtesting and none for local devices is satisfied. Resolves the executable from the tool manifest and never installs implicitly.
---

# airtest

Image-based and UI-tree driven game playtesting.

## Prerequisites

Apache-2.0, pip. Pairs with Poco for Unity and Unreal UI trees.

Resolve the executable at run time from `~/.agents/winthos/tools/airtest.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    python -m airtest run <script> --device <device>

## Authorization

Requires none for local devices. Refuse and ask if it is not present for this run.

## Cautions

The real upstream is AirtestProject/Airtest. Verify repository identity before installation.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
