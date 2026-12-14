---
name: orig-office-excel-excel
description: Read, analyze, or write spreadsheet data locally with recomputed counts and preserved formulas. Use when the user asks for an .xlsx, .csv, or .tsv task, table cleanup, or workbook analysis.
---

# Spreadsheet authoring and analysis

**Purpose.** Handle tabular data locally with counts and totals you can reproduce.

## When to use

- The artifact is .xlsx, .xlsm, .csv, or .tsv.
- The user asks to clean, join, transform, summarize, or create a table.
- Do not use for documents or slides. Route to the matching skill.

## Inputs

- The file path relative to the workspace and the transformation requested.
- For .xlsx, a Python interpreter with openpyxl, confirmed by probe.

## Method

1. Confirm the file type. CSV and TSV need only the standard library.
2. Probe for the library when needed: `python3 -c "import openpyxl; print(openpyxl.__version__)"`.
3. Read headers, row counts, and column types before transforming anything.
4. Apply the change. Preserve existing formulas unless flattening was requested.
5. Recompute totals with an executed script. Never add by hand.
6. Write to a new file unless an in-place edit was explicitly requested.
7. Re-open the output and verify counts, types, and totals.

## Checks

- Row and column counts are recomputed after write.
- Numeric types are preserved. Numbers do not become text silently.
- Formulas are not flattened to values unless asked.
- Totals are reproducible by the recorded command.
- The original file is untouched when writing a new one.

## Output

- The workbook or data file plus a summary with counts and the command used.
- A note on any rows dropped, coerced, or left unresolved.

## Failure and refusal

- Library absent and the task needs .xlsx: stop with a gate message naming openpyxl and the free local install command `python3 -m pip install openpyxl`, then wait for approval.
- Offer CSV as a clearly labeled fallback. No paid service and no upload of the data.
