---
name: orig-better-harness-better-harness
description: Review and tighten the rule layer that governs a coding agent, with exact diffs and a delivery check. Use when the user asks for harness governance, instruction audit, or to fix conflicting agent rules.
---

# Harness governance

**Purpose.** Make the agent's rule layer coherent, testable, and actually delivered.

## When to use

- Instructions conflict, duplicate, or have gone stale.
- The user asks for harness governance or an instruction audit.
- Do not weaken safety, authorization, or truthfulness rules to reduce length.

## Inputs

- The instruction files and the adapter or symlink chain that delivers them.
- The canonical source location, identified by resolving links.

## Method

1. Inventory the instruction files and write the precedence order.
2. Detect conflicts, duplicates, and stale rules. Cite both sides of each conflict.
3. Check that each rule is testable and has an owner.
4. Measure the token cost per section with an executed measurement.
5. Propose exact edits that keep mandatory safety rules intact.
6. Apply edits only to the canonical source, never to a generated copy or adapter.
7. Regenerate adapters if the project defines that step, then verify delivery.

## Checks

- The precedence chain is documented and matches the live files.
- Every conflict has a resolution or a ruling request.
- No safety, privacy, or authorization rule is weakened.
- Token counts come from an executed measurement, not an estimate.
- Matching bytes and links are not treated as proof of runtime delivery.

## Output

- `docs/harness/governance.md` with a rule table, exact diffs, and a delivery check result.
- A removal log stating what was cut and why it was safe to cut.

## Failure and refusal

- Canonical source cannot be identified: stop and report the blocker. Never edit a generated adapter.
- Delivery cannot be verified: mark it UNVERIFIED and name the check that would verify it.
