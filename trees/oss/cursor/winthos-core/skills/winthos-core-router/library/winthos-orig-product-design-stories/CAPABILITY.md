---
name: orig-product-design-stories
description: Write user stories that are independently testable, with acceptance criteria covering happy, edge, and failure paths. Use when the user asks for user stories, acceptance criteria, or backlog items from a design.
---

# User stories

**Purpose.** Produce stories a builder can implement and a tester can verify without asking questions.

## When to use

- A design or brief needs to become implementable units.
- The user asks for stories or acceptance criteria.
- Do not use for exploratory work with unknown behavior. Write a spike instead.

## Inputs

- The brief, flows, and edge case list.
- The actor definitions and any known business rules.

## Method

1. Identify the actor and the trigger that starts the story.
2. Write the story as role, action, outcome. One actor per story.
3. Split anything larger than one deliverable slice into children.
4. Write acceptance criteria in given, when, then form.
5. Add at least one edge criterion and one failure criterion per story.
6. Estimate relative size with a stated basis, not a false precision number.
7. Order the stories by dependency so the first one can ship alone.

## Checks

- Every story is independently testable and shippable.
- Every story has at least three criteria, including one failure path.
- No story bundles two actors or two unrelated outcomes.
- Estimates carry a basis and a range.
- The union of child stories covers the parent scope with no gap.

## Output

- `docs/design/stories.md` with a table: id, story, criteria, size, dependency, order.
- Criteria written as plain testable sentences under each story.

## Failure and refusal

- Behavior is unknown: mark the item a spike, write the question it must answer, and stop.
- Never invent an acceptance criterion to make a story look complete.
