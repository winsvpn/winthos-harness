---
name: orig-presentations-pptx
description: Create, read, or edit a PowerPoint deck locally with one idea per slide and a verified re-open. Use when the user asks for a .pptx, slides, or a presentation file.
---

# Presentation authoring

**Purpose.** Build a .pptx locally that reads clearly at projection distance.

## When to use

- The artifact is a PowerPoint deck.
- The user asks to create, read, or edit slides.
- Do not use for documents or spreadsheets. Route to the matching skill.

## Inputs

- The source material and the audience.
- A Python interpreter with python-pptx, confirmed by probe.

## Method

1. Confirm the artifact is .pptx and locate any existing deck.
2. Probe for the library: `python3 -c "import pptx; print(pptx.__version__)"`.
3. Read the existing slide count, layouts, and placeholders before editing.
4. Build one idea per slide: an assertion title plus supporting bullets.
5. Keep text inside placeholder bounds and font sizes readable when projected.
6. Back up the original before an in-place edit, then write the deck.
7. Re-open the saved deck and verify slide count and text content.

## Checks

- Slide count is recomputed after write.
- No text box overflows its placeholder by the stated estimate.
- Every slide has a title.
- Fonts and sizes are consistent across the deck.
- The original backup exists when an in-place edit was made.

## Output

- The .pptx plus a slide outline in Markdown with title and bullets per slide.
- The probe result and the generation script, recorded for reproducibility.

## Failure and refusal

- Library absent: stop with a gate message naming python-pptx and the free local install command `python3 -m pip install python-pptx`, then wait for approval.
- Offer a Markdown outline as a clearly labeled fallback. No paid deck service and no upload.
