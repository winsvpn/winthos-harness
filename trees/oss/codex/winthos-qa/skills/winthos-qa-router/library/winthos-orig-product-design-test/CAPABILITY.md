---
name: orig-product-design-test
description: Run task-based usability testing and report observed problems ranked by frequency and impact. Use when the user asks for usability testing, a user test, or evidence that people can complete tasks.
---

# Usability testing

**Purpose.** Watch real people try real tasks and report what actually blocked them.

## When to use

- A design or build needs evidence that tasks can be completed.
- The user asks for a usability test or moderated sessions.
- Do not use to validate a decision already made. Fix tasks before recruiting.

## Inputs

- The prototype or build, and the tasks that matter.
- Participants the user can reach, and consent to record.

## Method

1. Write three to five realistic, goal-based tasks. No step-by-step instructions.
2. Define success, failure, and a time limit per task.
3. Recruit five participants, or state the smaller count and its limitation.
4. Run think-aloud sessions. Do not lead, hint, or rescue early.
5. Record task success, time on task, errors, and verbatim quotes.
6. Rate each problem by frequency and impact using one stated scale.
7. Propose one fix per problem and re-test the top fix if time allows.

## Checks

- Tasks are goal-based, not instructions disguised as tasks.
- Every problem cites at least one observed instance.
- Success rates come from an executed recount, not hand arithmetic.
- Consent is recorded before any recording.
- No participant, quote, or result is invented.

## Output

- `docs/design/test.md` with a task table and a ranked problem list.
- A limitations note stating count, recruiting bias, and what was not tested.

## Failure and refusal

- No participants: deliver the test script, mark results NOT_COLLECTED, and offer a clearly labeled heuristic pass as a separate substitute.
- A task cannot be run on the available build: mark it blocked and name the missing capability.
