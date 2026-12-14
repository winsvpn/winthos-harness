---
name: orig-design-review-visual-regression-review
description: Detect and triage unintended visual change between two builds with recorded revisions and a stated diff threshold. Use when the user asks for visual regression, screenshot diffing, or unintended UI change detection.
---

# Visual regression review

**Purpose.** Separate intended visual change from accidental breakage between two builds.

## When to use

- A change may have altered screens nobody intended to touch.
- The user asks for visual regression or screenshot comparison.
- Do not claim a visual pass from reading code. Capture and compare.

## Inputs

- The baseline revision and the candidate revision.
- A free local capture tool, or a script that produces comparable images.

## Method

1. Record the baseline and candidate revisions.
2. Capture the same screens at the same viewport, state, and font loading.
3. Diff the images with a free local tool or a pixel comparison script.
4. State the threshold and account for anti-aliasing noise.
5. Separate intended change from regression using the change set as evidence.
6. Write the cause and the exact fix per regression.
7. Re-capture after the fix and confirm the diff is gone or approved.

## Checks

- Both revisions are recorded and reproducible.
- Viewport, state, and font loading are identical between captures.
- The threshold is stated before triage.
- Every regression has a cause and an exact fix.
- Intended changes carry written approval, not an assumption.

## Output

- `docs/review/visual-regression.md` with a diff table and image paths relative to the repo.
- Table columns: screen, diff percent, class, cause, fix, approval.

## Failure and refusal

- No capture tool available: deliver the capture script and mark the comparison NOT_RUN.
- Captures are not comparable: recapture. Never triage noise as a regression.
