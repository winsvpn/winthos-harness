---
name: orig-architecture-visualization-c4model
description: Describe a system at context, container, and component levels with consistent names and labeled relationships. Use when the user asks for C4 diagrams, architecture levels, or a structured system description.
---

# C4 model

**Purpose.** Show the same system at three zoom levels without mixing abstractions.

## When to use

- The user asks for C4 or leveled architecture diagrams.
- A system needs a shared vocabulary across teams.
- Do not use for a single-process script. One context diagram is enough.

## Inputs

- The system boundary, external actors, and known containers.
- Source, manifests, or deploy config that name the technologies.

## Method

1. Fix the system boundary and list external actors and systems.
2. Draw level 1 context: the system plus its neighbors and relationships.
3. Draw level 2 containers with responsibility and technology per container.
4. Draw level 3 components only for the container under discussion.
5. Label every relationship with a verb and a protocol or data type.
6. Keep element names identical across all levels.
7. Emit Mermaid blocks, or plain structured text when no renderer is present.

## Checks

- Each level has at most nine elements. Split if larger.
- Every relationship is directed and labeled.
- No level mixes abstraction: containers do not appear in the component diagram as peers.
- Element names match across levels exactly.
- The boundary is explicit and external systems are marked external.

## Output

- `docs/arch/c4.md` with three fenced diagram blocks and an element table.
- Table columns: element, level, responsibility, technology, source evidence.

## Failure and refusal

- Technology of a container unknown: mark it unknown. Do not guess a stack.
- No renderer available: deliver the diagram source and mark the visual check NOT_RUN.
