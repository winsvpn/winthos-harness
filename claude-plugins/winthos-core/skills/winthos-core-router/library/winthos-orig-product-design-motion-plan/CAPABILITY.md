---
name: orig-product-design-motion-plan
description: Plan interface motion with purpose, duration, easing, choreography, and a reduced-motion fallback. Use when the user asks for a motion plan, animation spec, or transition timing guidance.
---

# Motion plan

**Purpose.** Give every animation a job, a timing, and a way to be turned off.

## When to use

- A design needs transitions, feedback motion, or choreography.
- The user asks for an animation spec before code is written.
- Do not use for decorative motion with no user job. Recommend removing it.

## Inputs

- The flows and screens that change state.
- Platform capabilities and performance budget.

## Method

1. List the moments that need motion. One row per moment.
2. Assign each a purpose: orient, confirm, focus, or delight.
3. Pick duration and easing per moment, with a reason tied to the purpose.
4. Define choreography: what moves first, what follows, and the stagger.
5. Write the reduced-motion fallback for every moment.
6. Set performance limits: which properties may animate and the frame budget.
7. Produce the spec table and hand it to the motion code skill.

## Checks

- UI feedback durations sit between 120 and 400 ms unless a reason is written.
- Every moment has a reduced-motion alternative that still communicates the change.
- No motion blocks input or traps focus.
- Easing is named explicitly, never left as a default.
- Delight motion is optional and removable without losing information.

## Output

- `docs/design/motion-plan.md` with a table: moment, purpose, duration, easing, stagger, fallback.
- A short performance note naming the allowed properties.

## Failure and refusal

- The platform cannot express the chosen easing: state the nearest supported curve and the tradeoff.
- A moment has no user job: recommend cutting it and record the recommendation.
