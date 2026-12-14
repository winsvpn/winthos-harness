---
name: orig-product-management-roadmap-update
description: Update a roadmap from current evidence with a written reason per move and a preserved changelog. Use when the user asks to update a roadmap, re-plan quarters, or reflect new priorities in the plan.
---

# Roadmap update

**Purpose.** Change the plan for stated reasons without erasing what was promised before.

## When to use

- New evidence, slips, or constraints make the current roadmap wrong.
- The user asks for a roadmap update or re-plan.
- Do not delete history. Keep a changelog.

## Inputs

- The current roadmap and its last update date.
- Changes since then: shipped, slipped, new evidence, new constraints.

## Method

1. Load the current roadmap and record its version and date.
2. Collect the changes since the last update, each with a source.
3. Re-score only the affected items. Leave the rest alone.
4. Move items with a written reason per move.
5. Keep a changelog section listing every move, addition, and removal.
6. Re-check dependencies and capacity against the new ordering.
7. Publish the new version with a date and a summary of what changed.

## Checks

- Every moved item has a reason and a date.
- Nothing is deleted without a changelog entry.
- The capacity assumption is stated explicitly.
- Dependencies are still valid after the moves.
- Version and date appear at the top of the doc.

## Output

- `docs/product/roadmap.md` with a now-next-later table and a changelog.
- Table columns: item, horizon, reason for placement, dependency, owner, change note.

## Failure and refusal

- Prior roadmap missing: create a labeled first version and say history is unavailable.
- Never fabricate past commitments or backdate a decision.
