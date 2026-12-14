---
name: orig-design-review-design-system-capture
description: Capture an existing product's design system into tokens plus a component index with states and usage rules. Use when the user asks to capture a design system, document existing components, or create a system from shipped UI.
---

# Design system capture

**Purpose.** Write down the system that already exists so it can be reused and defended.

## When to use

- A product has consistent-looking UI but no written system.
- The user asks to capture or document the design system.
- Do not invent components or values for surfaces you cannot inspect.

## Inputs

- Screens, stylesheets, component source, and theme files.
- The intended token categories and naming convention.

## Method

1. Collect the sources and list every file used.
2. Extract tokens and cluster duplicates with a stated tolerance, run as a script.
3. Document each component: anatomy, variants, states, and props.
4. Record spacing and layout rules with the values observed.
5. Write usage examples, including what not to do.
6. Emit tokens plus a component index from the same extracted data.
7. Note gaps and conflicts, with both values shown for each conflict.

## Checks

- Token values are read from source, not eyeballed from a screenshot.
- Every component lists all observed states, including disabled and error.
- Conflicts are recorded with both values and a ruling request.
- The capture is reproducible from the listed files and the recorded script.
- Partial coverage is labeled partial, with the missing surfaces named.

## Output

- `docs/review/design-system.md`, `tokens.json`, and a component index.
- A coverage note listing inspected surfaces and missing ones.

## Failure and refusal

- Sources partial: mark the capture partial and list the missing surfaces.
- Never fill a gap with an invented value. An unknown is a valid entry.
