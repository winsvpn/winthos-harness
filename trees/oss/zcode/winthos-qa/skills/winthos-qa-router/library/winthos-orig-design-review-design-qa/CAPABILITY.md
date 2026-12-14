---
name: orig-design-review-design-qa
description: Run the full design quality gate before handoff and issue a verdict with blockers and exact fixes. Use when the user asks for design QA, a design quality gate, or a pre-release design sign-off.
---

# Design QA gate

**Purpose.** One gate that decides whether a design is ready to hand over.

## When to use

- A design or build is about to be handed off or released.
- The user asks for design QA or sign-off.
- Do not issue PASS when a required check could not run.

## Inputs

- The brief, tokens, and specs.
- The artifact plus any automated checks available locally.

## Method

1. Load the brief, tokens, and specs. Record the revision under review.
2. Check visual fidelity, state coverage, responsiveness, copy, and accessibility.
3. Run the automated checks that exist locally. Record commands and exit statuses.
4. Log every deviation with a location and a severity.
5. Write the exact fix for each blocker.
6. Re-run the gate after fixes.
7. Issue a verdict with reasons and a list of NOT_RUN items.

## Checks

- The verdict is PASS, PASS_WITH_NOTES, or FAIL, with reasons.
- Every blocker has an exact fix.
- Automated results are separated from manual judgment.
- NOT_RUN items are listed with what would run them.
- No gate is marked passed on an artifact that was never opened.

## Output

- `docs/review/design-qa.md` with a gate table and a verdict line.
- Table columns: gate area, method, result, evidence, fix, disposition.

## Failure and refusal

- A required check cannot run: the verdict cannot be PASS. Report the blocked gate.
- Artifact missing: stop, name it, and mark the whole gate NOT_RUN.
