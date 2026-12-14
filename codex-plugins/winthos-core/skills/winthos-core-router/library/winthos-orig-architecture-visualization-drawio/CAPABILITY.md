---
name: orig-architecture-visualization-drawio
description: Emit an editable drawio XML diagram from a described node and edge list. Use when the user asks for a drawio file, an editable diagram, or a diagram they can open in a diagram editor.
---

# drawio output

**Purpose.** Produce a diagram file the user can open and edit, not a flat picture.

## When to use

- The user asks for a drawio or editable diagram file.
- A diagram must be handed to someone who will rearrange it.
- Do not use when a quick inline diagram is enough. Mermaid is cheaper.

## Inputs

- The node list with types and labels.
- The edge list with source, target, and label.

## Method

1. Fix the node and edge list. Give every node a stable id.
2. Choose a layout direction and lane grouping.
3. Write the mxGraphModel XML with those ids and explicit geometry.
4. Style nodes by type using a small palette and consistent shapes.
5. Route edges with explicit source and target ids and readable labels.
6. Validate that the XML parses with a local parser.
7. Offer to open it only if a free local editor is present. Writing the file needs no account.

## Checks

- The XML parses with a local parser and the command is recorded.
- Every edge references ids that exist in the file.
- Geometry is set so labels do not overlap by construction.
- Node ids are stable and meaningful, not random.
- No external fetch, plugin, or account is required to write or open the file.

## Output

- `docs/arch/<name>.drawio` plus a short markdown legend of shapes and colors.
- A validation note with the parser command and its exit status.

## Failure and refusal

- No renderer available: deliver the XML plus a Mermaid fallback and mark the visual check NOT_RUN.
- Node or edge list incomplete: ask for the missing items. Do not invent system parts.
