---
name: orig-product-design-poster
description: Compose a poster with one focal message, a stated grid, and print or screen specs as local vector art. Use when the user asks for a poster, flyer, banner, or announcement graphic.
---

# Posters

**Purpose.** One message, one focal point, correct physical size, readable contrast.

## When to use

- The user needs a poster, flyer, banner, or event graphic.
- A message must land at a glance from a distance.
- Do not use for dense information. Use a document or a chart instead.

## Inputs

- The message, audience, viewing distance, and final size with units.
- Brand palette, type, and any required logo or legal line.

## Method

1. Fix the message, the audience, and the exact output size in pixels or millimeters.
2. Write the hierarchy: one focal line, one support line, one action.
3. Build a grid and set safe margins. Add bleed if the output is print.
4. Set the type scale so the focal line reads at the stated viewing distance.
5. Compose as local SVG or HTML at the exact size.
6. Check contrast, alignment, and that no text sits inside the trim or bleed zone.
7. Export a proof sheet and proofread every word against the source copy.

## Checks

- Exactly one focal point. A second competing element is a defect.
- Body text contrast is at least 4.5 to 1. Large display text at least 3 to 1.
- Margins and bleed are stated for print, or marked not applicable for screen.
- Output dimensions match the request exactly.
- All copy is proofread and matches the supplied source.

## Output

- `docs/design/poster.svg` plus `poster.md` with size, palette, type scale, and grid.
- A proof note listing what was checked and what could not be checked.

## Failure and refusal

- A raster finish is required and no image tool is approved: deliver the vector proof and state the gate.
- Copy or size is missing: ask. Do not guess a physical dimension for print.
