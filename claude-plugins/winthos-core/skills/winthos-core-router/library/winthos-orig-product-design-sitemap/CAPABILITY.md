---
name: orig-product-design-sitemap
description: Define the page tree, labels, and task paths that make an information architecture navigable. Use when the user asks for a sitemap, information architecture, navigation structure, or content grouping.
---

# Information architecture

**Purpose.** Make content findable by structuring it around tasks, not around the org chart.

## When to use

- A product has many pages and no agreed structure.
- Users cannot find things that exist.
- Do not use for a single-screen tool. There is no tree to build.

## Inputs

- A content inventory and the list of user tasks.
- Any existing navigation analytics the user supplies.

## Method

1. List content objects and the tasks that consume them.
2. Group by the user's mental model. Test the grouping against task wording.
3. Draft the tree. Keep primary tasks at depth three or less.
4. Name every node with a plain, unique label. Avoid internal jargon.
5. Walk each task and confirm a path exists. Record the path.
6. Add cross-links and search where a task legitimately lives in two places.
7. Run a quick tree test with a few people or a label-matching check.

## Checks

- Primary tasks sit at depth three or less.
- Every listed task has at least one path.
- Labels are unique and use plain words.
- Orphan nodes are listed and either placed or removed.
- The task-to-path table is complete, with no blank rows.

## Output

- `docs/design/sitemap.md` with an indented tree and a task-to-path table.
- A short note on grouping rationale and rejected groupings.

## Failure and refusal

- Content inventory is incomplete: mark unknown branches and stop before visual design.
- A task has no home: report it as a content gap, not a navigation bug.
