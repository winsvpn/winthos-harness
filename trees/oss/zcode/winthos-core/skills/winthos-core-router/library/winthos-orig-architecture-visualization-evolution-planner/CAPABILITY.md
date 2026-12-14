---
name: orig-architecture-visualization-evolution-planner
description: Plan staged moves from a current architecture to a target, each independent and reversible. Use when the user asks for an evolution plan, migration roadmap, or a strangler path for a legacy system.
---

# Architecture evolution plan

**Purpose.** Reach a target architecture through stages that each ship value and can be undone.

## When to use

- A target architecture is agreed and the path is not.
- The user asks for a migration or evolution plan.
- Do not use to justify a big-bang rewrite. Split it or recommend against it.

## Inputs

- The verified current state and the target state.
- Constraints: downtime tolerance, team capacity, compatibility promises.

## Method

1. Describe the current state and the target state with evidence for each.
2. List the gaps between them.
3. Split the gaps into stages that each ship observable value.
4. Per stage define the change, the compatibility shim, the data migration, and the rollback.
5. Order stages by risk and dependency. Put the reversible ones first.
6. Set an exit test per stage that proves it worked.
7. Check that the listed stages actually reach the target state.

## Checks

- Every stage is independently shippable.
- No stage requires a big-bang cutover.
- Each stage has a rollback and an exit test.
- Compatibility shims have a removal stage, so they do not become permanent.
- The target is reachable by the listed stages, with no gap left over.

## Output

- `docs/arch/evolution.md` with a stage table and a Mermaid timeline.
- Table columns: stage, change, shim, migration, exit test, rollback, risk.

## Failure and refusal

- A gap cannot be staged safely: mark it a decision needed and give two or three options with tradeoffs.
- Current state unverified: stop and run the exploration skill first. Do not plan from a guess.
