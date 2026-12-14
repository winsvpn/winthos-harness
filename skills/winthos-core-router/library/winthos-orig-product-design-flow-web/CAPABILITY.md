---
name: orig-product-design-flow-web
description: Specify multi-screen web flows with routes, branches, and every loading, empty, and error state. Use when the user asks for web flows, screen flow diagrams, or navigation and state specification.
---

# Web flows

**Purpose.** Specify a web flow completely enough that a builder never guesses a state.

## When to use

- A feature spans several screens or routes.
- The user asks for a flow diagram or screen specification.
- Do not use for native mobile navigation patterns. Use the mobile flow skill.

## Inputs

- The stories or brief for the feature.
- The routing convention and the data each screen needs.

## Method

1. Name the entry point and the exit condition.
2. List screens with their route names and their purpose.
3. Draw the happy path first as a Mermaid flowchart.
4. Add branches for error, empty, loading, permission denied, and offline.
5. Define per-screen data, validation rules, and what happens on invalid input.
6. Specify URL behavior, deep links, and what the back button does.
7. Write the screen table and check every branch returns to a known screen.

## Checks

- Every screen has loading, empty, and error states defined.
- Every branch terminates at a named screen. No dangling arrows.
- Route names are unique and follow the stated convention.
- Back button and refresh behavior are stated for each step.
- The Mermaid source parses, or is delivered as source marked unrendered.

## Output

- `docs/design/flow-web.md` with a fenced Mermaid block and a screen table.
- Table columns: screen, route, data, states, exits, back behavior.

## Failure and refusal

- Routing stack unknown: state the assumption and mark route names as placeholders to confirm.
- A branch has no defined destination: stop and ask. Do not invent a screen.
