---
name: orig-architecture-visualization-flow-visualizer
description: Turn a process or call sequence into a readable flow diagram with lanes and labeled branches. Use when the user asks to visualize a flow, sequence, process, or call path as a diagram.
---

# Flow visualization

**Purpose.** Make a process readable at a glance, including its failure branches.

## When to use

- A process, call sequence, or pipeline needs a diagram.
- The user asks to visualize a flow or sequence.
- Do not use for static structure. Use the C4 or system model skills.

## Inputs

- The source of truth: code, spec, or a described process.
- The actors or lanes involved.

## Method

1. Fix the start event and the end event.
2. List steps and decision points from the source, in order.
3. Assign lanes to actors so ownership is visible.
4. Draw the happy path first.
5. Add error, timeout, and retry branches.
6. Keep each diagram under fifteen nodes. Split larger flows into sub-flows.
7. Emit Mermaid and check that every decision has labeled exits.

## Checks

- Every decision has at least two labeled exits.
- No orphan node and no dangling edge.
- Every branch terminates or loops back to a named node.
- Retry loops have a bound, so the diagram cannot imply an infinite loop.
- The Mermaid source parses, or is delivered as source marked unrendered.

## Output

- `docs/arch/flow.md` with fenced Mermaid blocks and a step table.
- Table columns: step, actor, input, output, failure branch.

## Failure and refusal

- Source of truth ambiguous: mark the uncertain edge with a dashed style and list the question.
- No renderer present: deliver the source and mark the visual check NOT_RUN. Do not install silently.
