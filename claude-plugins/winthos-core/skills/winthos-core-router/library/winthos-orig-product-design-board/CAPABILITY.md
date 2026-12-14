---
name: orig-product-design-board
description: Fix a visual direction with references, direction words, palette, and type rules assembled as a local contact sheet. Use when the user asks for a moodboard, visual direction, or style exploration.
---

# Moodboard

**Purpose.** Settle the visual direction with explicit rules instead of vague adjectives.

## When to use

- The look and feel is undecided and blocking design work.
- The user asks for a moodboard or style exploration.
- Do not use when a brand system already exists. Capture it instead.

## Inputs

- Reference material the user supplies or that is free to inspect.
- Brand constraints and the audience context.

## Method

1. Collect references. Record the source and the license or permission for each.
2. Extract palette, type, shape, texture, and imagery rules from the references.
3. Write five to eight direction words. Each must be visible in a reference.
4. Assemble a local contact sheet as HTML or SVG with the extracted values.
5. Record what was rejected and why, so the direction is a choice not a default.
6. Check contrast pairs in the palette before presenting it.
7. Get a direction ruling and write it into the brief.

## Checks

- Every direction word has a visible example in the sheet.
- The palette lists hex values and at least one checked contrast pair.
- Rejected options are recorded with reasons.
- No copyrighted asset is copied into the deliverable. References are cited, not embedded.
- The sheet opens locally without any network call.

## Output

- `docs/design/board.html` or `board.svg` plus `board.md` with rules and rejections.
- A direction statement of two sentences.

## Failure and refusal

- No image tool is approved: deliver the text direction plus an SVG color and type sheet, and say raster references need a user-approved image tool.
- References cannot be sourced freely: use abstract color and type studies and label the limitation.
