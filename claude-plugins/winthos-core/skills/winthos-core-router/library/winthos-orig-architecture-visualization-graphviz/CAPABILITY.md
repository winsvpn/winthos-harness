---
name: orig-architecture-visualization-graphviz
description: Emit DOT source for large graphs and render to SVG only when a free local renderer is present. Use when the user asks for graphviz, DOT output, or a large dependency or call graph diagram.
---

# Graphviz output

**Purpose.** Handle graphs too large for hand layout, with source that stays reproducible.

## When to use

- The graph has many nodes and needs automatic layout.
- The user asks for graphviz or DOT output.
- Do not use for a nine-node diagram. Mermaid is simpler and inline.

## Inputs

- The node and edge list built from local evidence.
- The grouping or ranking the reader needs.

## Method

1. Build the node and edge list from source, search, or a manifest.
2. Pick the engine: dot for hierarchy, neato for clusters, fdp for dense graphs.
3. Write DOT with rank direction and subgraph grouping.
4. Set a readable font and a node shape per type.
5. Probe for the renderer with a command and record the result.
6. Render to SVG only if the renderer is present.
7. If absent, deliver the DOT plus a Mermaid fallback for the readable subset.

## Checks

- The DOT parses. Record the parse or render command and its exit status.
- Node ids are unique and every edge references declared nodes.
- Rank direction is stated explicitly.
- Renderer presence is probed and reported, never assumed.
- The graph source is regenerable from the recorded extraction command.

## Output

- `docs/arch/<name>.dot`, and `<name>.svg` when rendered, plus a markdown note.
- The note records the engine, the probe result, and the extraction command.

## Failure and refusal

- Renderer absent: do not install it silently. Deliver the source, state the gate, and offer the Mermaid fallback.
- Graph too large to read: split by subgraph and deliver an index diagram.
