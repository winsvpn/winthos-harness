---
name: orig-product-design-prd
description: Write the design-led product requirements doc covering stories, flows, states, edge cases, metrics, and rollout. Use when the user asks for a PRD from a design, or a requirements doc that engineering can build from.
---

# Design PRD

**Purpose.** Turn a design into requirements that are testable, sourced, and honest about unknowns.

## When to use

- A design is agreed and needs a build contract.
- The user asks for a PRD covering flows, states, and edge cases.
- Do not use for early ideation. Frame and scope first.

## Inputs

- The brief, scope, flows, edge cases, and metrics.
- Known dependencies, constraints, and open decisions.

## Method

1. State the problem, the audience, and the evidence behind them.
2. List goals and non-goals with measures for each goal.
3. Write user stories with acceptance criteria, including failure paths.
4. Specify flows, states, and edge cases by reference to the design docs.
5. List dependencies, risks, and open questions with an owner each.
6. Define success metrics with formulas and a rollout plan.
7. Set review checkpoints and the date the PRD will be revisited.

## Checks

- Every requirement is testable by a named method.
- Every requirement has a source: evidence, brief, or a labeled assumption.
- Open questions are listed with owners, not buried in prose.
- Metrics have formulas and data sources.
- Scope matches the agreed slice exactly.

## Output

- `docs/design/prd.md` with Problem, Goals, Stories, Flows, Edges, Dependencies, Risks, Metrics, Rollout, Reviews.
- A status line: ready for build, or blocked on the listed decisions.

## Failure and refusal

- A requirement depends on an undecided policy: mark it blocked and name the decision needed.
- Never present an assumption as a fact. Label it and give the test that would confirm it.
