---
name: orig-qoder-duck-ip-hood-duck
description: Craft a tool-agnostic image prompt for a hooded duck mascot variant that preserves the established identity anchors. Use when the user asks for a themed hood duck, a mascot variant, or a new headpiece in an existing series.
---

# Hooded duck mascot prompt craft

**Purpose.** Write a prompt that produces a new variant without drifting the established character.

## When to use

- The user asks for a themed hood duck or a new variant in an existing mascot series.
- A prompt must be portable across image tools.
- Do not use to imitate a protected third-party character. Decline and offer an original design.

## Inputs

- The identity anchors the user supplies: body shape, face, palette, material, hood style.
- The new theme and the single headpiece element that expresses it.

## Method

1. Load the identity anchors. Write them as a fixed list that will not change.
2. Fix the new theme and exactly one headpiece element that carries it.
3. Write the prompt in a fixed order: subject, identity anchors, hood theme, pose, expression.
4. Continue the order: material and lighting, background, composition, negative constraints.
5. Keep the anchor wording byte-identical across variants so drift is detectable.
6. Add a consistency checklist for comparing the output against the anchors.
7. State that rendering requires a user-approved image tool. Do not call any backend yourself.

## Checks

- The prompt names every identity anchor from the supplied list.
- Exactly one theme change per variant. Two changes make drift unattributable.
- No third-party character name or protected asset is referenced.
- Negative constraints forbid identity drift: body shape, face, and palette stay fixed.
- The prompt is tool-agnostic and contains no backend, key, or account instruction.

## Output

- `docs/mascot/<variant>.md` with the prompt, the anchor list, and the consistency checklist.
- A one-line note on what changed and what was held constant.

## Failure and refusal

- Identity anchors missing: ask for them or a reference image. Do not invent a new identity.
- No image tool approved: deliver the prompt only and state that rendering did not run.
