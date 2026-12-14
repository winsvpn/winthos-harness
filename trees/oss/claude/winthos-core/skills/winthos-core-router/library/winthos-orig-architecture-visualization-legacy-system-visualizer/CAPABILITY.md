---
name: orig-architecture-visualization-legacy-system-visualizer
description: Map an undocumented legacy system with confidence labels and safe change seams. Use when the user asks to map a legacy system, understand undocumented code, or find where it is safe to change.
---

# Legacy system mapping

**Purpose.** Map what is actually there, label how sure you are, and find safe seams.

## When to use

- Documentation is missing or wrong and the system must be changed.
- The user asks to map a legacy or undocumented system.
- Do not propose a refactor before the seams and tests are identified.

## Inputs

- Source, config, job definitions, and data store schemas.
- Any observed runtime behavior the user can supply.

## Method

1. Inventory entry points, scheduled jobs, and data stores from files and config.
2. Trace the paths that carry business value. Ignore the rest for now.
3. Mark dead and duplicated code with the evidence for calling it dead.
4. Record undocumented behavior as observed or inferred, never as assumed fact.
5. Draw the as-is map with a confidence label on every node.
6. List the seams where a change is safest, with the test that would guard each.
7. Propose a strangler path that replaces one seam at a time.

## Checks

- Every node carries a confidence label: observed, inferred, or unknown.
- Every claim cites a file path relative to the repo root.
- No refactor is proposed without a named seam and a guarding test.
- Data stores and their owners are listed.
- Dead code claims are backed by a search that found no callers.

## Output

- `docs/arch/legacy.md` with an as-is diagram, a confidence table, and a seam list.
- A characterization test plan for the behaviors that must not change.

## Failure and refusal

- Behavior cannot be observed: mark it unknown and propose a characterization test before any change.
- No test harness exists: report that as the first blocker. Do not recommend a rewrite.
