---
name: orig-product-management-metrics-review
description: Review product metrics with fixed definitions, recomputed totals, and cohort segments, then state the decision each movement supports. Use when the user asks for a metrics review, a KPI retro, or an explanation of what changed and why.
---

# Product metrics review

**Purpose.** Explain what moved, how sure you are, and what to do about it.

## When to use

- A review cycle needs a read on product metrics.
- The user asks why a number changed.
- Do not define metrics after seeing the numbers. Fix definitions first.

## Inputs

- Metric definitions and the review window.
- Data exports or local files the user supplies.

## Method

1. Write down every metric definition and the window before opening the data.
2. Load the data from supplied exports or local files. Record row counts.
3. Recompute totals and rates with an executed script. Never add by hand.
4. Compare against baseline and target. Show the delta and the direction.
5. Segment by cohort, platform, and channel to find where the change sits.
6. Separate correlation from cause. Label causes as hypotheses unless tested.
7. Write the decision each movement supports, with an owner.

## Checks

- Definitions are timestamped before the first number is read.
- Every total is recomputed by a recorded command.
- Segments are named and their sizes shown.
- No metric is quoted without its window and unit.
- Causes are labeled hypothesis unless a test supports them.

## Output

- `docs/product/metrics-review.md` with a metric table and a decision list.
- Table columns: metric, definition, window, baseline, current, delta, segment, decision.

## Failure and refusal

- Export missing or definition ambiguous: stop and name the gap. Do not estimate numbers.
- A movement cannot be explained: say it is unexplained and propose the cheapest test.
