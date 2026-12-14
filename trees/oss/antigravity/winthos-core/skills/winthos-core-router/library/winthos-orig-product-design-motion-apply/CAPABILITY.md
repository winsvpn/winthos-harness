---
name: orig-product-design-motion-apply
description: Turn a motion plan into working CSS or JS with reduced-motion support and cleanup. Use when the user asks to implement animations, apply a motion spec, or write transition code.
---

# Motion code

**Purpose.** Implement the motion plan so it runs smoothly and can be switched off.

## When to use

- A motion plan exists and needs code.
- The user asks to add or fix a transition or animation.
- Do not use without a plan. Write the plan first or ask for the timing.

## Inputs

- The motion spec table.
- The component source and the platform's animation capabilities.

## Method

1. Read the motion plan. Confirm durations, easing, and fallbacks.
2. Choose the mechanism: CSS transition, CSS animation, Web Animations, or requestAnimationFrame.
3. Animate transform and opacity where possible. Avoid layout-triggering properties.
4. Wire the reduced-motion media query or the platform equivalent.
5. Add cleanup for listeners, timers, and animation handles on unmount.
6. Test in a local browser. Trigger the motion and the reduced-motion path.
7. Measure frame cost and record the device, browser, and method used.

## Checks

- No layout-triggering property is animated in a loop.
- The reduced-motion preference is respected and verified, not assumed.
- Animations cancel on unmount and leave no running timer.
- Measured frame time is reported with hardware and browser identified.
- The implemented timing matches the spec table numerically.

## Output

- The patched component files, plus `docs/design/motion-apply.md` with the measurement note.
- A diff summary listing each changed file and the motion it implements.

## Failure and refusal

- No browser available to verify: deliver the code marked unverified and list the exact manual check.
- The plan conflicts with platform limits: report the conflict and propose the nearest supported motion. Do not silently change the spec.
