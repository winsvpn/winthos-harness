---
name: orig-product-design-metric
description: Define the primary metric and guardrails that show whether a design worked, with formulas and decision triggers. Use when the user asks for design metrics, success measures, or how to tell if a change helped.
---

# Design metrics

**Purpose.** Pick measures that can actually change a decision, and define them precisely.

## When to use

- A design needs success criteria before or after launch.
- The user asks how to measure whether a change worked.
- Do not use to retro-fit a metric that flatters a result already seen.

## Inputs

- The goal from the brief and the data sources that exist.
- The decision the metric is supposed to trigger.

## Method

1. Restate the goal in one sentence.
2. Pick one primary metric and at most two guardrails.
3. Define each metric: formula, source, window, and unit.
4. Set a baseline. If none exists, mark it unknown and plan the measurement.
5. Set a target with a reason tied to the goal, not a round number.
6. Name the decision each metric triggers and who makes it.
7. Check that the metric cannot be gamed without harming the user.

## Checks

- The formula is computable from data that actually exists.
- Baseline exists or is explicitly marked unknown.
- A guardrail covers the main risk the primary metric could hide.
- Each metric has an owner and a review date.
- No metric is defined without a window and a unit.

## Output

- `docs/design/metric.md` with a table: metric, role, formula, source, window, baseline, target, decision, owner.
- A short note on how each metric could be gamed and the counter-check.

## Failure and refusal

- The data source does not exist: propose the instrumentation needed and stop. Do not report numbers you cannot compute.
- The goal is unclear: ask. A metric without a decision is decoration.
