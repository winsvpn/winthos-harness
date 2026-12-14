---
name: orig-web-novel-studio-novel-review
description: Review a chapter or arc for craft, pacing, and reader payoff with line-level fixes that preserve voice. Use when the user asks for a novel critique, chapter review, or editorial feedback on fiction.
---

# Novel quality review

**Purpose.** Tell the author what is not working, where, and how to fix it in their voice.

## When to use

- A chapter or arc is drafted and needs editorial judgment.
- The user asks for a critique or beta read.
- Do not rewrite the author's voice. Suggest, then let them rule.

## Inputs

- The chapters in scope, the outline, and the style guide.
- The continuity ledger, if it exists.

## Method

1. Read the promise made to the reader in the premise.
2. Check hook, escalation, and payoff per chapter.
3. Check scene purpose. Flag any scene with no job.
4. Check dialogue voice separation and info-dump density.
5. Check prose clarity, repetition, and filter words.
6. Check continuity against the ledger.
7. Rate issues by severity and write exact line-level fixes.

## Checks

- Every issue cites chapter and line.
- Every fix preserves the author's voice and the established facts.
- The severity scale is stated once and used consistently.
- Pacing claims are backed by scene or word counts from an executed recount.
- No plot hole is closed by inventing a new fact.

## Output

- `docs/novel/review.md` with an issue table and suggested rewrites.
- Table columns: id, chapter, line, issue, severity, suggested fix.

## Failure and refusal

- Outline or ledger missing: review craft only and mark continuity NOT_RUN.
- A fix would change canon: propose it as a decision for the author, not as an edit.
