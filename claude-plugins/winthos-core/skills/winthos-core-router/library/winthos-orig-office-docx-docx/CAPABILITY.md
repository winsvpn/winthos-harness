---
name: orig-office-docx-docx
description: Create, read, or edit a local Word document with free local tooling and a verified re-open. Use when the user asks for a .docx, a Word document, or edits to an existing Word file.
---

# Word document authoring

**Purpose.** Produce or edit a .docx locally, then prove the change landed.

## When to use

- The artifact is a Word document.
- The user asks to create, read, or edit a .docx.
- Do not use for plain text, spreadsheets, slides, or PDF. Route to the matching skill.

## Inputs

- The target file path relative to the workspace, and the content or edit request.
- A Python interpreter with python-docx, confirmed by probe.

## Method

1. Confirm the task is a .docx artifact and locate the file.
2. Probe for the library: `python3 -c "import docx; print(docx.__version__)"`.
3. Read the structure first: paragraphs, tables, styles, and any tracked changes.
4. Back up the original before an in-place edit.
5. Apply the smallest change. Preserve styles, numbering, and existing tracked changes.
6. Re-open the saved file and verify the change is present.
7. Recount paragraphs and tables before and after, and report the deltas.

## Checks

- The file opens after write, verified by re-reading it.
- Paragraph and table counts are recomputed, not estimated.
- Styles are unchanged unless the task asked for a style change.
- No macro and no external link is added.
- The original backup exists when an in-place edit was made.

## Output

- The .docx in the workspace plus a short change note with before and after counts.
- The probe result and the script used, recorded for reproducibility.

## Failure and refusal

- Library absent: stop and report a gate message naming python-docx and the free local install command `python3 -m pip install python-docx`, then wait for approval.
- Offer a Markdown or HTML draft as a clearly labeled fallback. Never route the file through a paid conversion service.
