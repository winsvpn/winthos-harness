---
name: orig-product-design-avatar
description: Specify a reusable avatar or character mark as local vector art plus a tool-agnostic raster prompt. Use when the user asks for an avatar, mascot mark, profile icon, or character identity asset.
---

# Avatar art

**Purpose.** Produce an identity mark that stays recognizable from 24 pixels to a poster.

## When to use

- The user needs an avatar, mascot, or profile mark.
- An existing mark needs size variants or a monochrome version.
- Do not use to imitate a protected third-party character. Decline and offer an original mark.

## Inputs

- Usage context, target sizes, and any existing identity anchors.
- Palette and shape constraints from the brand or brief.

## Method

1. Fix the usage context and the smallest size the mark must survive.
2. Define the shape language and the palette in plain rules.
3. Draw a local SVG master on a square viewBox with clean geometry.
4. Derive size variants and a single-color version from the same geometry.
5. Check legibility at 24 pixels by rendering or by inspecting the simplified path.
6. Write a tool-agnostic image prompt for raster variants, listing identity anchors.
7. Record the license or permission for every reference used.

## Checks

- The SVG is valid, self-contained, and has no external fetch.
- The mark is legible at 24 pixels and at 512 pixels.
- The monochrome version keeps the identity without color cues.
- No third-party character or protected asset is reproduced.
- The prompt names every identity anchor so variants stay consistent.

## Output

- `docs/design/avatar.svg` plus `avatar.md` with the prompt, variants, and rules.
- A variant list with intended pixel sizes.

## Failure and refusal

- Raster rendering needs a user-approved image tool. Without one, deliver the SVG and prompt only and say rendering did not run.
- Identity anchors missing: ask for them or a reference. Do not invent a new identity.
