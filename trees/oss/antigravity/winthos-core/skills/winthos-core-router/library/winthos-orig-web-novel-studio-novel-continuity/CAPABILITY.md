---
name: orig-web-novel-studio-novel-continuity
description: Keep names, timeline, ages, and world facts consistent across chapters with a ledger and a contradiction log. Use when the user asks for continuity checking, canon tracking, or to find plot inconsistencies.
---

# Continuity tracking

**Purpose.** Catch contradictions while they are still cheap to fix.

## When to use

- Chapters accumulate and facts start to drift.
- The user asks for a continuity or canon check.
- Do not use as a craft review. Use the novel review skill for that.

## Inputs

- All chapters in scope and the continuity ledger.
- The world rules and cast sheet.

## Method

1. Build or load the ledger of entities, facts, and timeline events.
2. Scan each chapter for names, places, ages, dates, abilities, and objects.
3. Compare every mention against the ledger entry.
4. Log contradictions with chapter, line, and both conflicting values.
5. Propose the minimal fix: edit the chapter, or amend the ledger with a reason.
6. Apply the chapter edit and the ledger update together, never one alone.
7. Re-scan the affected chapters and confirm the contradiction is gone.

## Checks

- The scan covered every chapter in scope, with the count recorded.
- Each contradiction cites both sides with chapter and line.
- Fixes are minimal and preserve the author's voice.
- Timeline ordering is verified by an executed sort, not by eye.
- Ledger and chapter edits land atomically, so no half-updated state remains.

## Output

- An updated `continuity.md` plus a contradiction table and the applied ledger diff.
- Table columns: id, entity, chapter A, chapter B, conflict, fix, status.

## Failure and refusal

- Two chapters disagree and the intended truth is unclear: list both readings and ask for a ruling.
- Never pick a canon silently. A wrong canon choice propagates into every later chapter.
