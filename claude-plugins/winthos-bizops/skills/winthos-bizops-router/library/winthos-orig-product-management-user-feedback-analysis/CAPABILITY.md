---
name: orig-product-management-user-feedback-analysis
description: Turn raw feedback into a published codebook, reproducible theme counts, and prioritized actions. Use when the user asks to analyze user feedback, reviews, tickets, or survey responses.
---

# User feedback analysis

**Purpose.** Convert raw comments into themes with counts you can reproduce and actions you can own.

## When to use

- Feedback volume is too large to read linearly.
- The user asks for feedback, review, or ticket analysis.
- Do not treat a feature request as a problem. Separate the two.

## Inputs

- The feedback export or local files.
- The product surfaces and user segments involved.

## Method

1. Load the export. Record source, date range, and item count.
2. Normalize each item to source, date, segment, and verbatim text.
3. Deduplicate and keep the merged ids under the surviving item.
4. Build a codebook, then code every item into themes.
5. Count themes with an executed script. Record the command.
6. Weight by severity and segment value. Separate requests from problems.
7. Rank the themes and propose one action per theme with an owner.

## Checks

- The codebook is published with the report.
- Counts are reproducible by the recorded command.
- Every theme cites at least one verbatim quote.
- Single-source themes are labeled as such.
- Personal data is minimized to what the analysis needs.

## Output

- `docs/product/feedback-analysis.md` with a theme table and representative quotes.
- Table columns: theme, count, weight, type, quote, action, owner.

## Failure and refusal

- Export unreadable: stop, name the file and the parse error, and report NOT_RUN.
- Never invent feedback or inflate a count to make a theme look urgent.
