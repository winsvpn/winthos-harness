---
name: winthos-meshoptimizer
description: Invoke meshoptimizer to compress meshes for mobile build size and draw-call reduction. Use automatically when the task needs to compress meshes for mobile build size and draw-call reduction, even if meshoptimizer is not named explicitly. Resolves the executable from the tool manifest and never installs implicitly.
---

# meshoptimizer

Compress meshes for mobile build size and draw-call reduction.

## Prerequisites

MIT. Provides gltfpack.

Resolve the executable at run time from `~/.agents/winthos/tools/meshoptimizer.json`, key `executable`.
Never hardcode a path. If the manifest or the executable is missing, report UNAVAILABLE and stop.
Do not install, download, update, or select a cloud provider implicitly.

## Invocation

    gltfpack -i <in> -o <out>

## Authorization

No special authorization beyond the user's request.

## Cautions

Direct win for mobile game build size.

## Reporting

State what actually ran, the exact command, the exit status, and the output path. Separate
observed results from planned steps. Never report a scan as clean when the scanner errored or
loaded no rules.
