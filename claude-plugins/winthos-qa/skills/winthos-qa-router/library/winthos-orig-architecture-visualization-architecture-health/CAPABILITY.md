---
name: orig-architecture-visualization-architecture-health
description: Score structural health of a codebase and return ranked repairs with exact fixes. Use when the user asks for an architecture health review, coupling or layering analysis, or structural debt assessment.
---

# Architecture health review

**Purpose.** Measure structural weakness and hand back repairs that can be applied.

## When to use

- The user asks for an architecture health or structural review.
- Before a refactor, to know which seams are risky.
- Do not use as a style lint. Focus on structure, not formatting.

## Inputs

- The repo scope and one baseline revision.
- Free local analysis tools, or static reading when none are present.

## Method

1. Fix the scope and record the baseline revision.
2. Measure coupling, import cycles, layering violations, duplication, and dead code.
3. Record the exact command for every measurement, with its output summary.
4. Check test coverage of the risky seams. Note where no test exists.
5. Rate each finding by severity and confidence, with evidence.
6. Write an exact fix per finding: diff, replacement code, or precise steps.
7. Rank the top five repairs by payoff against cost.

## Checks

- Every finding cites a file and line, or a named module.
- Every measurement comes from an executed command that is recorded.
- No score is asserted without evidence.
- Every fix is implementable by another engineer without re-deriving it.
- Review stays read-only. Fixes are labeled PROPOSED, never applied.

## Output

- `docs/arch/health.md` with a score table, findings, and a ranked repair list.
- Per finding: severity, priority, confidence, impact, evidence, exact fix, required test, rollback.

## Failure and refusal

- Repo or baseline missing: report EXACT_PATCH_BLOCKED with the missing artifact name and stop.
- A measurement tool is absent: say which checks are NOT_RUN and give the static substitute.
