---
name: orig-architecture-visualization-risk-quality-reviewer
description: Rank architectural risk and quality debt with evidence, scores, and exact remedies. Use when the user asks for an architecture risk review, quality assessment, or ranked technical risk register.
---

# Risk and quality review

**Purpose.** Rank what could hurt the system and name the exact remedy for each.

## When to use

- The user asks for an architecture risk or quality review.
- Before a launch, migration, or major change.
- Do not use as a general code style review. Keep the scope structural.

## Inputs

- The scope and one baseline revision.
- Known incidents, constraints, and existing controls.

## Method

1. Fix the scope and record the baseline revision.
2. List risks across reliability, security, data integrity, performance, and maintainability.
3. Score likelihood and impact with a stated basis and evidence per risk.
4. Check existing controls. Credit a control only when its presence is verified.
5. Write an exact fix or mitigation per risk.
6. Rank by exploitability or blast radius, not by how loud the risk sounds.
7. Name the residual risk that remains after the proposed fixes.

## Checks

- Every risk has evidence, a score basis, and an implementable fix.
- Controls are credited only when verified in the actual files or config.
- The ranking is reproducible from the published scores.
- No risk is closed without a verification step.
- The review is read-only. Fixes are labeled PROPOSED.

## Output

- `docs/arch/risk.md` with a risk table: id, evidence, likelihood, impact, fix, residual.
- Per finding: severity, priority, confidence, required test, and rollback for consequential fixes.

## Failure and refusal

- Baseline missing: report EXACT_PATCH_BLOCKED with the artifact name and stop.
- A fix needs a decision above your authority: give ranked options with tradeoffs and ask.
