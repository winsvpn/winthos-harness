---
name: orig-product-design-frame
description: Turn a vague request into one testable problem statement with a named user, evidence, and ranked assumptions. Use when the user asks to frame the problem, write a problem statement, or clarify what to design before any solution work.
---

# Problem framing

**Purpose.** Convert a loose request into a problem statement that can be tested and argued with.

## When to use

- The ask names a solution but not the problem behind it.
- Stakeholders disagree about what is broken.
- Do not use once a problem is already agreed and signed off.

## Inputs

- The raw request, verbatim.
- Any evidence the user already has: tickets, analytics exports, notes.

## Method

1. Restate the request in one sentence without changing its intent.
2. Separate the reported symptom from the suspected cause. List both.
3. Name the user, their situation, and the moment the problem bites.
4. Write the problem as one sentence with a measurable gap. No solution words.
5. List what is explicitly out of scope for this framing.
6. List every assumption. Give each a cheap test that would confirm or kill it.
7. Read the statement back to the requester and record agreement or dissent.

## Checks

- The problem statement is one sentence and contains no product or feature name.
- A named user and a named situation appear in it.
- The gap is measurable, or the doc says plainly that no measure exists yet.
- At least three assumptions are listed, each with a test.
- Evidence is separated from inference by label.

## Output

- `docs/design/frame.md` with sections: Problem, User, Evidence, Assumptions, Out of scope, Open questions.
- One line at the top stating whether the framing is agreed or still a hypothesis.

## Failure and refusal

- No evidence available: label the framing a hypothesis, list the evidence needed, and stop before solution design.
- Requester will not confirm the user or the gap: ask one focused question. Do not invent a user.
