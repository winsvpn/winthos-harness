---
name: orig-product-design-retro
description: Run a blameless retrospective that produces at most three owned improvements and checks the previous cycle's actions. Use when the user asks for a retro, postmortem, or lessons-learned review of a design cycle.
---

# Retrospective

**Purpose.** Learn from a cycle and leave with owned actions, not a list of complaints.

## When to use

- A design cycle, launch, or incident has ended.
- The user asks for a retro or lessons learned.
- Do not use to assign blame. Redirect to causes and systems.

## Inputs

- The window under review and its goal.
- Facts: what shipped, what slipped, incidents, metrics.

## Method

1. Fix the window and the goal of the review.
2. Gather facts first. Separate them from opinions in the doc.
3. Collect what worked and what hurt, from everyone involved.
4. Find causes. Ask why until the cause is a system, not a person.
5. Pick at most three improvements. More than three will not happen.
6. Assign an owner and a due date to each improvement.
7. Check the previous retro's actions. Mark done, or carried with a reason.

## Checks

- Every improvement has an owner and a date.
- Previous actions are marked done or carried with a reason.
- Facts and opinions are labeled separately.
- No more than three new actions.
- Each action has a way to verify it worked.

## Output

- `docs/design/retro.md` with Facts, Themes, Causes, Actions, Previous actions.
- An action table: id, action, owner, due date, verification.

## Failure and refusal

- Facts missing: label the theme as opinion and write how to measure it next cycle.
- A cause points at a person: reframe to the system that allowed it. Do not record blame.
