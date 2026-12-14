---
name: orig-architecture-visualization-system-modeler
description: Build one consistent system model that context, flow, and deployment views derive from. Use when the user asks for a system model, a single source of architecture truth, or consistent multi-view diagrams.
---

# System model

**Purpose.** One element list, many views, no contradictions between them.

## When to use

- Several diagrams disagree about names or boundaries.
- The user asks for a system model or a single architecture source of truth.
- Do not use for a one-off sketch. Model only what will be reused.

## Inputs

- Verified exploration, deploy config, and source evidence.
- The views the audience needs.

## Method

1. Define the element types: actor, container, component, store, queue, external.
2. List elements with responsibility, technology, and source evidence.
3. List relationships with direction, protocol, and the data carried.
4. Record invariants and who owns each element.
5. Check the model for cycles, orphans, and duplicate names.
6. Derive the context, flow, and deployment views from the same element list.
7. Verify that no derived view contains an element absent from the model.

## Checks

- One name per element across every view.
- Every relationship has a protocol and a direction.
- Invariants are stated with an owner.
- Derived views contain no element that is absent from the model.
- Conflicts between sources are recorded, not silently resolved.

## Output

- `docs/arch/model.md` with an element table, a relationship table, and derived Mermaid views.
- A conflict log listing disagreements and the ruling needed.

## Failure and refusal

- Two sources disagree about an element: record both and mark the conflict. Do not pick silently.
- Evidence missing for an element: mark it unknown and exclude it from derived views until confirmed.
