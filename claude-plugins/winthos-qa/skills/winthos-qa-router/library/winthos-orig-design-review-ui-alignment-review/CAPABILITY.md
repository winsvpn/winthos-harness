---
name: orig-design-review-ui-alignment-review
description: Compare a shipped screen against the approved design with numeric measurements and a stated tolerance. Use when the user asks for UI alignment, pixel fidelity, or design-versus-implementation comparison.
---

# UI alignment review

**Purpose.** Measure the gap between approved design and shipped screen, then close it.

## When to use

- A screen shipped and fidelity is disputed.
- The user asks for pixel or alignment comparison.
- Do not review without an approved baseline. That is an opinion, not a review.

## Inputs

- The approved design at a named revision.
- The built screen at the same viewport and device pixel ratio.

## Method

1. Load the approved design and the built screen at the same viewport and state.
2. State the tolerance before comparing. Write it down.
3. Overlay or compare side by side.
4. Measure spacing, type size, color, and alignment numerically with units.
5. List every deviation that exceeds the tolerance.
6. Classify each as must-fix or acceptable, with a reason.
7. Write the exact fix and re-compare after it lands.

## Checks

- Measurements are numeric with units, not adjectives.
- The tolerance was stated before the comparison.
- Every deviation has a classification and an exact fix.
- Comparison used the stated viewport and device pixel ratio.
- Font loading and asset state were identical in both captures.

## Output

- `docs/review/ui-alignment.md` with a deviation table.
- Table columns: element, property, design value, build value, delta, class, fix.

## Failure and refusal

- Approved design missing: stop and name it. Do not substitute a guess.
- Captures differ in state or font loading: recapture. A false deviation wastes more time than the recapture.
