---
name: orig-product-management-prioritization
description: Rank a backlog with a published formula, computed scores, and a sensitivity check on the top items. Use when the user asks to prioritize, rank a backlog, or decide what to build next.
---

# Prioritization

**Purpose.** Make the ranking reproducible so people can argue with the inputs, not the outcome.

## When to use

- A backlog exceeds capacity and a cut line is needed.
- The user asks to prioritize or rank work.
- Do not rank by whoever spoke loudest. Publish the formula.

## Inputs

- The decision, the capacity, and the candidate items.
- Evidence for value, effort, reach, and confidence per item.

## Method

1. Fix the decision and the capacity in one line each.
2. Choose one method: value versus effort, RICE, or a weighted score. State the formula.
3. Score every item with evidence per input. Label estimates as estimates.
4. Compute the ranks with an executed script. Record the command.
5. Run a sensitivity check on the top items using the estimate ranges.
6. Draw the cut line and list what is deferred with a revisit trigger.
7. Record dissent and the reason someone might override the ranking.

## Checks

- The formula is published before the ranking is shown.
- Inputs are sourced or labeled as estimates with ranges.
- Ranks are computed, not hand-ordered.
- The sensitivity check shows whether the top three are stable.
- Every deferred item has a revisit trigger.

## Output

- `docs/product/prioritization.md` with a scored table and the cut line.
- Table columns: item, inputs, score, rank, stable under sensitivity, decision.

## Failure and refusal

- Inputs are guesses: label them, show the range, and show how the ranking changes at the range ends.
- Capacity unknown: ask. A ranking without a cut line is just a list.
