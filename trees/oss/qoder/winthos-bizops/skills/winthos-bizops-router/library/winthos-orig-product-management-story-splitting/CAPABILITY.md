---
name: orig-product-management-story-splitting
description: Split an epic or oversized story into independently shippable pieces whose union still covers the parent. Use when the user asks to split stories, break down an epic, or make backlog items smaller.
---

# Story splitting

**Purpose.** Make big stories small without losing scope or shipping dead ends.

## When to use

- A story is too large for one iteration.
- The user asks to split an epic or break down a story.
- Do not split by technical layer alone. Each piece must deliver value.

## Inputs

- The parent story or epic and its outcome.
- The agreed slice size and known dependencies.

## Method

1. Restate the parent outcome in one sentence.
2. Choose a split axis: workflow step, data variant, platform, rule complexity, or happy path first.
3. Produce child stories that each deliver observable value.
4. Write acceptance criteria per child, including a failure path.
5. Order the children by dependency and risk.
6. Check that the union of children covers the parent scope with no gap.
7. Flag any child still larger than the agreed slice and split it again.

## Checks

- Every child is independently shippable and testable.
- The union equals the parent scope. No gap and no overlap.
- Each child has at least three criteria, including one failure path.
- No child exceeds the agreed slice size.
- The split axis is named, so the reasoning is reviewable.

## Output

- `docs/product/story-split.md` with a parent-child table and criteria per child.
- A coverage line showing the parent scope mapped to child ids.

## Failure and refusal

- A split leaves a non-shippable piece: mark it an enabler with an explicit reason and a follow-up story.
- The parent outcome is unclear: ask. Splitting an unclear goal produces unclear pieces.
