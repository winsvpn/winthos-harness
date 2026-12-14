---
name: orig-design-review-design-debt-review
description: Find, count, and price design debt such as hardcoded values and one-off components, then order the consolidation. Use when the user asks about design debt, style inconsistency, or the cost of hardcoded UI values.
---

# Design debt review

**Purpose.** Name the debt that slows future work and put a cost on it.

## When to use

- Styles are inconsistent and every change costs more than it should.
- The user asks for a design debt or consistency review.
- Do not label something debt without a concrete cost.

## Inputs

- The codebase scope and the token or library baseline.
- Search access for counting occurrences.

## Method

1. Inventory hardcoded colors, spaces, fonts, radii, and one-off components.
2. Count occurrences with an executed search. Record the command.
3. Group the findings by root cause, not by file.
4. Estimate the cost of each group in rework time and inconsistency risk.
5. Propose a consolidation order that pays back fastest first.
6. Define the payoff test that proves the debt is gone.
7. Note which groups are intentional exceptions and should stay.

## Checks

- All counts come from executed commands recorded in the report.
- Every group has a root cause and an exact fix.
- No item is called debt without a stated cost.
- The payoff test is observable, not a feeling of tidiness.
- Intentional exceptions are listed so they are not "fixed" later.

## Output

- `docs/review/design-debt.md` with a debt table and a consolidation plan.
- Table columns: group, root cause, count, cost, fix, payoff test.

## Failure and refusal

- Codebase cannot be searched: stop and name the missing access. Do not estimate counts by hand.
- No token baseline exists: recommend capturing one first, and scope the review to counting only.
