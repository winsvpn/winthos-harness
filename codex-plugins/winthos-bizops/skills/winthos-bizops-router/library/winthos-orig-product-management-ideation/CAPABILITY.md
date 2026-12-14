---
name: orig-product-management-ideation
description: Generate a wide idea set against a stated goal, then narrow to three finalists with cheap tests and kill conditions. Use when the user asks for ideation, brainstorming, or product idea generation.
---

# Product ideation

**Purpose.** Produce enough distinct ideas that the best one is a real choice, not a default.

## When to use

- A goal exists and the solution space is open.
- The user asks for brainstorming or idea generation.
- Do not use without a goal. Ideas without a goal are noise.

## Inputs

- The goal, the user, and the hard constraints.
- Any evidence about the problem worth solving.

## Method

1. Restate the goal and the constraint in two lines.
2. Generate at least twelve ideas across distinct angles, not twelve variants of one.
3. Group them by theme so the space is visible.
4. Score each on value, effort, and risk using one stated scale.
5. Pick the top three. Write why each beat the others.
6. Write the cheapest test for each finalist that could change the ranking.
7. Name what would kill each idea, so failure is detectable early.

## Checks

- At least twelve ideas exist before narrowing.
- Scores use one published scale with a basis per input.
- Each finalist has a cheap test and a kill condition.
- No idea is accepted only because it is familiar.
- The angles are genuinely distinct, checked against the theme grouping.

## Output

- `docs/product/ideation.md` with the idea list, scores, finalists, tests, and kill conditions.
- A one-line statement of the goal the ideas serve.

## Failure and refusal

- Goal unclear: ask for it first. Do not generate against a guessed goal.
- Evidence contradicts a favorite idea: report the contradiction. Do not bury it in scoring.
