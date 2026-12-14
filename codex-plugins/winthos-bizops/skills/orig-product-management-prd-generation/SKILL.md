---
name: orig-product-management-prd-generation
description: Generate a complete PRD from a product idea plus evidence, with testable requirements and owned open questions. Use when the user asks to write a PRD, product requirements, or a spec for a new feature.
---

# PRD generation

**Purpose.** Produce a requirements doc that engineering can build and test without guessing.

## When to use

- A product idea needs a build contract.
- The user asks for a PRD or product requirements.
- Do not use for early ideation. Frame the problem and gather evidence first.

## Inputs

- The problem, the target user, and the evidence behind them.
- Constraints, dependencies, and the success measure.

## Method

1. Capture the problem, the user, and the evidence in three short sections.
2. Define goals, non-goals, and one primary success metric with a formula.
3. Write user stories with acceptance criteria, including failure paths.
4. Specify scope, dependencies, and risks with an owner per risk.
5. List open questions with an owner and a date each.
6. Define rollout stages and the measurement plan per stage.
7. Set the review date and the condition that would reopen the PRD.

## Checks

- Every requirement is testable by a named method.
- The primary metric has a formula and a data source.
- Non-goals are present, so scope has a boundary.
- Every open question has an owner.
- No market number or user claim appears without a source.

## Output

- `docs/product/prd.md` with Problem, Goals, Stories, Scope, Dependencies, Risks, Metrics, Rollout, Open questions.
- A status line: ready for build, draft hypothesis, or blocked on listed decisions.

## Failure and refusal

- Evidence missing: label the PRD a draft hypothesis and list the research needed before commitment.
- Never invent market size, adoption, or user quotes to fill a section.
