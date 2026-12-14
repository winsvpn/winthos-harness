---
name: orig-design-review-ui-designer
description: Design a concrete screen or component from a brief, covering every state and using tokens. Use when the user asks to design a UI screen, a component, or a layout for a specific task.
---

# UI design

**Purpose.** Produce a screen or component that a builder can implement without guessing.

## When to use

- A brief exists and a concrete interface is needed.
- The user asks to design a screen, component, or layout.
- Do not produce decorative screens with no task. Ask for the goal first.

## Inputs

- The goal, the user, and the constraints.
- The token set, platform, and content inventory.

## Method

1. Restate the goal, the user, and the constraints in three lines.
2. List content and actions in priority order.
3. Choose the layout and grid for the target widths.
4. Set type scale, spacing, and color from tokens, not raw values.
5. Design every state: default, hover, focus, active, disabled, loading, empty, error.
6. Write the spec. Add local HTML or component code when the user asks for it.
7. Check contrast, target size, and keyboard order before handing over.

## Checks

- Every state in the list is designed, not only the happy one.
- The primary action is obvious within two seconds of looking.
- Contrast and target size meet the stated level, with numbers shown.
- Tokens are used instead of raw values. Exceptions are documented.
- The spec is implementable without asking the designer a question.

## Output

- `docs/review/ui-design.md` with layout, states, tokens, and interaction notes.
- Optional local HTML or component files when code was requested.

## Failure and refusal

- Brief lacks a goal or an audience: ask before designing.
- Tokens missing: capture or define them first. Do not hardcode a palette and call it a system.
