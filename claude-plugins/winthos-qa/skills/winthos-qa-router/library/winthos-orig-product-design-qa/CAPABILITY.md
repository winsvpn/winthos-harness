---
name: orig-product-design-qa
description: Verify that a built interface matches its design spec, classifying each difference as drift, bug, or intentional change. Use when the user asks for design QA, implementation fidelity checks, or spec-versus-build comparison.
---

# Design QA

**Purpose.** Compare the build to the spec and account for every difference.

## When to use

- Engineering delivered a screen and fidelity is in question.
- The user asks for design QA or a spec compliance pass.
- Do not use before a spec exists. Capture or write the spec first.

## Inputs

- The design spec, tokens, and the approved screens.
- The running build or the component source.

## Method

1. Load the spec and the build at the same viewport and state.
2. Compare layout, spacing, type, color, and states side by side.
3. Capture each difference with a screen or file reference.
4. Classify each as spec drift, bug, or intentional change.
5. Write the exact fix, or the exact spec update for an intentional change.
6. Re-verify after the change at the same viewport and state.
7. Issue a verdict with the checked revision recorded.

## Checks

- Comparison is done at every stated breakpoint, not only desktop.
- Every difference has a classification and a reference.
- Token values are compared numerically, not by eye.
- Intentional changes carry a written reason and an approver.
- Runtime checks are separated from static checks, with NOT_RUN where applicable.

## Output

- `docs/design/qa.md` with a difference table: id, location, spec value, build value, class, fix.
- A verdict line: PASS, PASS_WITH_NOTES, or FAIL, with reasons.

## Failure and refusal

- The build cannot be run: mark runtime checks NOT_RUN and list the static comparisons performed.
- No spec exists: stop and name the missing baseline. A comparison without a baseline is an opinion.
