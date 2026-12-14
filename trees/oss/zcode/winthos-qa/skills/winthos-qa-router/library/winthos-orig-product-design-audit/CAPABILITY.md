---
name: orig-product-design-audit
description: Audit an existing interface against stated design lenses and return one exact fix per finding. Use when the user asks for a design audit, a critique of current screens, or a review of design quality with remedies.
---

# Design audit

**Purpose.** Review what exists, name what is weak, and hand back fixes someone can apply.

## When to use

- The user asks for an audit, critique, or health check of current screens.
- Before a redesign, to know what is worth keeping.
- Do not use for a screen that does not exist yet. Use the brief skill instead.

## Inputs

- The artifact: screens, component source, stylesheets, or a running local build.
- The brief or goals the design is supposed to serve.

## Method

1. Capture the current state. Record file paths or screen names for everything reviewed.
2. Pick the lenses: clarity, hierarchy, consistency, state coverage, accessibility, copy.
3. Walk each screen once per lens. Log findings as you go, not from memory.
4. Give each finding an id, a location, severity, confidence, and the evidence.
5. Write one implementable fix per finding: exact value, selector, or replacement text.
6. Order the fixes so the cheap high-value ones land first.
7. Re-check the artifact after fixes and mark each finding closed or still open.

## Checks

- Every finding cites a screen or a file plus an element.
- Every finding has a fix that another person could apply without re-deriving it.
- Severity uses one published scale. Confidence is stated separately.
- No finding rests on taste alone without a stated user impact.
- Counts of findings come from an executed recount.

## Output

- `docs/design/audit.md` with a findings table: id, location, lens, severity, evidence, fix.
- A closing line with counts by severity and the review disposition.

## Failure and refusal

- Artifact cannot be opened: stop, name the missing input, and mark the audit NOT_RUN.
- A fix needs a product decision: list two options with tradeoffs and ask. Do not decide silently.
