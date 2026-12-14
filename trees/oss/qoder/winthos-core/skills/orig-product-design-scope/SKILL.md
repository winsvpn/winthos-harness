---
name: orig-product-design-scope
description: Cut a design effort down to the smallest shippable slice with explicit in-scope, out-of-scope, and deferred lists. Use when the user asks to scope work, define an MVP slice, or stop a design from growing.
---

# Scoping

**Purpose.** Bound a design effort so it can actually be delivered and judged.

## When to use

- The request lists more work than the time or tooling allows.
- A slice must be chosen before design or build starts.
- Do not use to re-scope work already under construction without a ruling.

## Inputs

- The agreed problem statement.
- Candidate features, constraints, and the available time or budget.

## Method

1. List every candidate feature as one line each.
2. Score each on user value and effort using one stated scale.
3. Pick the smallest slice that still proves the core value.
4. Write the in-scope list and the out-of-scope list side by side.
5. Name dependencies, blockers, and the tooling each item needs.
6. Set a stop condition: what must be true to call the slice done.
7. Record every deferred item with a trigger that would bring it back.

## Checks

- Every in-scope item traces to the problem statement.
- The out-of-scope list is not empty.
- Every deferred item has a revisit trigger, not just a wish.
- Effort is a range with a stated basis, never a single confident number.
- The stop condition is observable, not a feeling.

## Output

- `docs/design/scope.md` with In scope, Out of scope, Deferred, Dependencies, Stop condition.
- A one-line slice statement at the top.

## Failure and refusal

- The slice cannot be built with free local tooling: report the exact gap and propose a smaller slice.
- Pressure to add scope mid-work: record the request as deferred and ask for a ruling. Never expand silently.
