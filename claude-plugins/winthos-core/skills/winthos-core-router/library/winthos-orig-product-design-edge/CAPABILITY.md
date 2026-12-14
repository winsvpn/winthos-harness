---
name: orig-product-design-edge
description: Enumerate the abnormal paths a design must survive and write expected behavior for each unhandled case. Use when the user asks for edge cases, boundary conditions, or what happens when things go wrong.
---

# Edge cases

**Purpose.** Find the abnormal paths before users find them for you.

## When to use

- A flow is drafted and needs hardening.
- The user asks what happens on empty, invalid, slow, or denied input.
- Do not use as a substitute for the happy path. Draft that first.

## Inputs

- The flow spec and the list of inputs and state variables.
- Known limits: quotas, timeouts, permissions, concurrency.

## Method

1. List every input and every state variable the flow touches.
2. Build a boundary table: empty, one, many, maximum, invalid, duplicate.
3. Add environment classes: slow, offline, denied, expired, concurrent, interrupted.
4. Walk each class against each step of the flow.
5. Mark each case handled or unhandled, with the evidence for handled.
6. Write the expected behavior for every unhandled case.
7. Add a regression note per case so the fix stays fixed.

## Checks

- Every boundary class in the list was considered, including the ones marked not applicable.
- Each unhandled case has an expected behavior and an owner.
- No case is marked handled without a file, screen, or test reference.
- Concurrency and interruption are covered, not only input validation.
- Case count comes from an executed recount of the table.

## Output

- `docs/design/edge.md` with a case table: id, trigger, expected, status, fix, owner.
- A short list of cases that need a product ruling.

## Failure and refusal

- Expected behavior is a product decision: list options with tradeoffs and ask. Do not decide silently.
- A case cannot be tested with available tooling: mark it untestable and give the manual check.
