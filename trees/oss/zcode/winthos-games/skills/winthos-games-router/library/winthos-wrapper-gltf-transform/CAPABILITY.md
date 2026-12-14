---
name: winthos-gltf-transform
description: Invoke gltf-transform to optimize and validate glTF assets. Use automatically when the task needs to optimize and validate glTF assets, even if gltf-transform is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# gltf-transform

Optimize and validate glTF assets.

## Prerequisites

MIT, npm. Pin an exact version.

Resolve the executable at run time from `~/.agents/winthos/tools/gltf-transform.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    gltf-transform optimize <in> <out>

## Authorization

No special authorization beyond the user's request.

## Cautions

Best glTF CLI for a scriptable asset gate.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
