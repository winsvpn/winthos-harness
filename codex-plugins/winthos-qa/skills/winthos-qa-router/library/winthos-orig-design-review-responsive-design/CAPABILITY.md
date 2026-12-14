---
name: orig-design-review-responsive-design
description: Review layout behavior across phone, foldable, tablet, and desktop widths and return exact CSS fixes. Use when the user asks for responsive review, breakpoint testing, or layout behavior on small screens.
---

# Responsive design review

**Purpose.** Prove the layout survives every width the product claims to support.

## When to use

- A screen must work on phone, foldable, tablet, and desktop.
- The user asks for responsive or breakpoint review.
- Do not claim coverage for a device class you could not exercise.

## Inputs

- The breakpoint set and the test widths.
- The running build or the layout source.

## Method

1. Fix the breakpoint set and the exact test widths, including the smallest supported.
2. Check reflow, overflow, and truncation at each width.
3. Check touch target size and thumb reach on touch widths.
4. Check foldable hinge and posture behavior where the product claims support.
5. Check zoom to 200 percent and landscape orientation.
6. Log each failure with the width and the element selector.
7. Write the exact CSS or layout fix and verify it at the failing width.

## Checks

- No horizontal scroll at any tested width.
- No text clipped or overlapping at any tested width.
- Touch targets are at least 44 by 44 CSS pixels on touch widths.
- Every failure cites a width plus a selector.
- Each fix is re-verified at the width where it failed.

## Output

- `docs/review/responsive.md` with a width-by-issue table and patches.
- A coverage line naming the widths and device classes actually exercised.

## Failure and refusal

- A device class cannot be exercised: mark it NOT_RUN and give the manual steps.
- No browser available: deliver static layout analysis labeled as such, and list the runtime checks not run.
