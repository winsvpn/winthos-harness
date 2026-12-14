---
name: orig-product-design-check
description: Run a fast pre-handoff design check against the brief and log deviations with exact fixes. Use when the user asks for a design check, a pre-handoff review, or a quick pass before shipping a design.
---

# Design check

**Purpose.** A short gate that catches brief violations before handoff.

## When to use

- A design is about to be handed to engineering.
- The user asks for a quick check rather than a full audit.
- Do not use as a replacement for accessibility or usability testing.

## Inputs

- The brief, the scope, and the token set.
- The deliverables to check.

## Method

1. Load the brief goals and the token set.
2. Check each deliverable against every brief goal. Record pass or fail per goal.
3. Verify states, copy, spacing, and token usage on each screen.
4. Log deviations with a screen or file location.
5. Rate each deviation as blocker or minor with a reason.
6. Write the exact fix for each deviation.
7. Re-run the check after fixes and update the verdict.

## Checks

- Every brief goal has an explicit pass or fail line.
- Blockers are listed separately from minor items.
- Each deviation has a fix someone can apply directly.
- No pass is claimed without opening the artifact.
- The verdict is one of PASS, PASS_WITH_NOTES, FAIL, and carries reasons.

## Output

- `docs/design/check.md` with a goal-by-goal table and a blocker list.
- A verdict line at the top with the date and the checked revision.

## Failure and refusal

- Artifact missing: stop, name it, and mark the affected checks NOT_RUN.
- A blocker needs a product ruling: list the options and ask. Do not downgrade a blocker to minor to pass the gate.
