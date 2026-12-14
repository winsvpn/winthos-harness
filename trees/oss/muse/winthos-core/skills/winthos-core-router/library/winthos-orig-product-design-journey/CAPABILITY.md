---
name: orig-product-design-journey
description: Map one actor's end-to-end journey with actions, feelings, pains, and owned fixes. Use when the user asks for a user journey, experience map, or to find where users drop off.
---

# User journey

**Purpose.** See the whole experience so the worst moment gets fixed first.

## When to use

- A flow spans screens, channels, or time and nobody sees the whole.
- The user asks where people give up.
- Do not use for a single interaction. Use the flow skills instead.

## Inputs

- One actor, one goal, and the touchpoints involved.
- Any drop-off or timing data the user supplies.

## Method

1. Fix the actor and the goal. One journey per doc.
2. List stages from first trigger to post-use outcome.
3. Per stage record action, touchpoint, thought, feeling, and pain.
4. Mark the moments of truth that decide whether the goal is met.
5. Quantify drop-off where data exists. Label stages with no data as unmeasured.
6. Propose one fix per pain, each with an owner and a cost note.
7. Walk the journey against the real product to confirm the stages exist.

## Checks

- Stages cover before, during, and after use.
- Every pain has evidence or is labeled assumed.
- Every fix maps to a pain id. No orphan fixes.
- No metric is quoted without a source and a window.
- The journey was checked against the actual product, not only imagined.

## Output

- `docs/design/journey.md` with a stage table and a ranked pain-and-fix list.
- A one-line statement of the worst moment and its owner.

## Failure and refusal

- Data missing: label the stage unmeasured and write how to measure it next.
- Two actors mixed into one journey: split the doc. Do not average their experiences.
