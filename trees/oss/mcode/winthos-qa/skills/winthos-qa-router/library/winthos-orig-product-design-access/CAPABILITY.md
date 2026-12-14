---
name: orig-product-design-access
description: Audit and fix accessibility against named WCAG success criteria, with numeric contrast and keyboard checks. Use when the user asks for accessibility, a11y, WCAG compliance, or screen reader and keyboard support.
---

# Accessibility

**Purpose.** Make the interface usable by keyboard, screen reader, low vision, and motor-impaired users.

## When to use

- The user asks for accessibility, a11y, or WCAG conformance.
- Before shipping any interactive surface.
- Do not claim conformance from static reading alone. Runtime checks are separate.

## Inputs

- The target level: A or AA, and the surfaces in scope.
- The running build or the component source, plus the token values.

## Method

1. Fix the target level and list the success criteria it implies.
2. Test keyboard order, focus visibility, and the absence of traps.
3. Check names, roles, and values for every control.
4. Compute text and UI contrast numerically from the actual color values.
5. Check motion, flashing, timeouts, and whether they can be paused or extended.
6. Check touch target size and reflow at 200 percent zoom.
7. Test with a screen reader where one is available. Write exact fixes per finding.

## Checks

- Normal text contrast is at least 4.5 to 1. Large text and UI parts at least 3 to 1.
- Every control has an accessible name.
- Focus is visible and the order is logical. No keyboard trap.
- Each finding cites the WCAG success criterion id.
- Runtime checks and static checks are reported separately, with NOT_RUN where applicable.

## Output

- `docs/design/access.md` with findings, criterion ids, evidence, and code-level fixes.
- A conformance statement that names the level and the checks actually run.

## Failure and refusal

- No screen reader or browser available: mark those checks NOT_RUN and give the manual script.
- Never report a pass from static reading alone. Never suppress a finding to reach a level.
