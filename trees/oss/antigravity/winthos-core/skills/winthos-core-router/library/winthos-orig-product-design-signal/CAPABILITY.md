---
name: orig-product-design-signal
description: Turn scattered feedback into a deduplicated, ranked signal list with sources and counts. Use when the user asks to make sense of feedback, find recurring complaints, or separate signal from noise.
---

# Feedback signals

**Purpose.** Convert a pile of comments into a short ranked list of things worth fixing.

## When to use

- Feedback arrives from many channels and nobody can see the pattern.
- The user asks what people are actually complaining about.
- Do not use for a single comment. Read it and respond directly.

## Inputs

- Feedback exports or local files the user supplies.
- The product surfaces the feedback could refer to.

## Method

1. Load every source. Record source name, date range, and item count per source.
2. Normalize each item to: source, date, verbatim quote, affected surface.
3. Deduplicate. Keep one id and list the merged ids under it.
4. Tag theme and sentiment with a small published codebook.
5. Count frequency with an executed script. Weight by recency and severity.
6. Separate signal from noise: one-off venting, duplicates, and out-of-scope asks.
7. Rank the top items and give each one proposed next action with an owner.

## Checks

- Every item keeps a traceable source and date.
- All counts come from an executed recount, never hand arithmetic.
- Merged duplicates list the ids they absorbed.
- Personal data is minimized to what the task needs. No names beyond necessity.
- The codebook is published with the report so the coding is reproducible.

## Output

- `docs/design/signal.md` with a ranked table: rank, theme, count, weight, quote, action, owner.
- The script or command used for counting, recorded inline.

## Failure and refusal

- Export missing or unreadable: stop, name the file and the parse error, report NOT_RUN.
- Never invent feedback or inflate a count to make a theme look important.
