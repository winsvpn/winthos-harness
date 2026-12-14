---
name: orig-design-review-accessibility-review
description: Review a UI change set for accessibility regressions and return exact patches with WCAG criterion ids. Use when the user asks for an accessibility review of a diff, component change, or new screen.
---

# Accessibility review

**Purpose.** Catch accessibility regressions in a change set before they ship.

## When to use

- A diff touches controls, colors, focus, or semantics.
- The user asks for an accessibility review of a change.
- Do not use as a full product audit. Scope it to the change set.

## Inputs

- The change set and the target WCAG level.
- The component source and the token values it uses.

## Method

1. Fix the change set and the target level. Record the baseline revision.
2. Diff the semantics: roles, accessible names, focus handling, and tab order.
3. Compute contrast numerically for every changed color pair.
4. Check keyboard and screen reader paths on each changed control.
5. Check motion, flashing, and touch target size on changed surfaces.
6. Log findings with the WCAG success criterion id and the exact location.
7. Write the exact patch per finding and re-check after it lands.

## Checks

- Every changed control has an accessible name.
- Contrast is computed from actual values, with the numbers shown.
- Focus order is verified at runtime or marked NOT_RUN.
- Each finding carries a criterion id and an applicable diff.
- Static review and runtime verification are labeled separately.

## Output

- `docs/review/accessibility.md` with findings, criterion ids, evidence, and patches.
- A disposition line per check: PASSED, FAILED, NOT_RUN, or UNVERIFIED.

## Failure and refusal

- No runtime available: run static checks only, mark runtime items NOT_RUN, and give the manual script.
- Never claim a conformance level from static reading alone.
