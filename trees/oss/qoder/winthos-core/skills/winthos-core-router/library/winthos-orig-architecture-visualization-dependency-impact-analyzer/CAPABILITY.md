---
name: orig-architecture-visualization-dependency-impact-analyzer
description: Predict what breaks when a module or contract changes, with a dependent list and a migration order. Use when the user asks for dependency impact, blast radius, or change impact analysis before a refactor.
---

# Dependency impact

**Purpose.** Know what breaks before the change lands, and in what order to migrate.

## When to use

- A signature, schema, or module boundary is about to change.
- The user asks for blast radius or impact analysis.
- Do not use for a purely local change with no exported surface.

## Inputs

- The exact change: symbol, signature, or contract before and after.
- The repo at a named baseline revision.

## Method

1. Fix the change and write its exact before and after signature.
2. Build the import and call graph from local source with free tools or search.
3. List direct dependents, then transitive dependents, with depth stated.
4. Check tests, configs, jobs, docs, and generated artifacts that reference the symbol.
5. Classify each dependent as breaking, behavioral, or cosmetic.
6. Propose a migration order that keeps the build green at each step.
7. Write the rollback for the whole change and for each stage.

## Checks

- Dependents were found by an executed search, and the command is recorded.
- Transitive depth is stated, not implied.
- Every breaking dependent has a migration step.
- Generated files are excluded from the edit list. Edit the source or generator instead.
- Dynamic dispatch and reflection paths are flagged as unverified.

## Output

- `docs/arch/dependency-impact.md` with a dependent table and a migration order.
- Table columns: dependent, kind, depth, impact class, migration step, test.

## Failure and refusal

- The graph cannot be built for dynamic paths: mark them unverified and list the manual checks.
- Baseline missing: report the blocker and stop. Do not analyze a moving tree.
