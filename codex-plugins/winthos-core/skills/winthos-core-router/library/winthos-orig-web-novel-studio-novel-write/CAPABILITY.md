---
name: orig-web-novel-studio-novel-write
description: Draft a chapter that advances plot and character while honoring the continuity ledger and style guide. Use when the user asks to write a chapter, continue a serial, or draft the next scene block.
---

# Chapter drafting

**Purpose.** Write a chapter that moves the story and does not break what came before.

## When to use

- The outline beat is known and a chapter is due.
- The user asks to write or continue the story.
- Do not draft without reading the ledger. Retcons are expensive.

## Inputs

- The outline beat, the style guide, and the continuity ledger.
- The previous chapter's ending, for voice and momentum.

## Method

1. Read the beat, the style guide, and the ledger entries for entities in this chapter.
2. Fix the chapter goal, the turn, and the exit hook in three lines.
3. Draft in scene blocks. Ground each scene in place, body, and sensory detail.
4. Keep dialogue distinct per character. Use subtext instead of stated feelings.
5. End on a question, a reversal, or a cost paid. Not on a summary.
6. Update the ledger with every new fact, name, date, or object introduced.
7. Self-check against the style guide and the ledger before handing over.

## Checks

- The chapter has a goal, a conflict, and a turn.
- No new fact contradicts the ledger.
- Tense and person match the style guide throughout.
- Word count sits inside the agreed range, verified by a count.
- Every named entity is already in the cast or added to the ledger in this pass.

## Output

- `chapters/<nn>-<slug>.md` plus a ledger diff listing added or changed facts.
- A three-line note: chapter goal, turn, exit hook.

## Failure and refusal

- A needed fact is missing from the ledger: stop and ask, or record a clearly labeled new fact.
- Never silently retcon an earlier chapter. Propose the edit and get a ruling.
