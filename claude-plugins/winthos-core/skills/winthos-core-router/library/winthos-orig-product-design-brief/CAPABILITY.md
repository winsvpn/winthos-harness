---
name: orig-product-design-brief
description: Write the one-page design brief that all later design work answers to. Use when the user asks for a design brief, a creative brief, or a single agreed reference for goals and constraints.
---

# Design brief

**Purpose.** One page that settles goals, constraints, and success before pixels move.

## When to use

- Design work is about to start and nothing is written down.
- Different people hold different versions of the goal.
- Do not use as a substitute for a full requirements doc on a large build.

## Inputs

- The framed problem and the agreed scope.
- Brand, platform, technical, deadline, and accessibility constraints.

## Method

1. Pull the problem statement and scope in verbatim. Do not reword them.
2. State the audience and the context of use in two sentences.
3. List goals. Give each one a measure that would show it was met.
4. List non-goals so the boundary is explicit.
5. List constraints with their source. Mark any constraint that is assumed.
6. Define success measures and the date they will be read.
7. List deliverables and review points. Get explicit agreement recorded.

## Checks

- The brief fits one page.
- Every goal has a measure. No goal is a vague adjective.
- Every constraint is sourced or labeled assumed.
- The deliverables list matches the agreed scope exactly.
- Agreement is recorded with a name or role and a date.

## Output

- `docs/design/brief.md` with Problem, Audience, Goals, Non-goals, Constraints, Success, Deliverables, Reviews.
- A status line: agreed, or awaiting ruling on the listed conflict.

## Failure and refusal

- Goals conflict: surface the conflict, give two options with tradeoffs, ask for a ruling.
- A constraint is unknown: mark it unknown and name who can answer. Do not assume a brand rule.
