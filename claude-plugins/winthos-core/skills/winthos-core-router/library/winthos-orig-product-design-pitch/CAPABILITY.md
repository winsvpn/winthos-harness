---
name: orig-product-design-pitch
description: Build a short decision-seeking pitch deck as a slide-by-slide narrative with evidence per claim. Use when the user asks for a pitch deck, investor slides, or a presentation that asks for a decision.
---

# Pitch deck

**Purpose.** Tell a short story that ends in a specific ask, with evidence behind every claim.

## When to use

- The user needs to persuade a named audience to decide something.
- A deck must be drafted before visual polish.
- Do not use for a teaching lecture or a status report. Those need different spines.

## Inputs

- The ask, the audience, and the time available.
- Evidence: metrics, research, prototypes, costs.

## Method

1. Name the ask and the audience in one line each.
2. Write the story spine: problem, insight, solution, proof, ask.
3. Draft one idea per slide. Write each title as an assertion, not a topic label.
4. Attach evidence to every claim. Label anything unproven as an assumption.
5. Write speaker notes that carry the detail the slide omits.
6. Cut to ten slides or fewer unless the user asked for more.
7. Build a local PPTX only if a free local library is present. Otherwise deliver the outline.

## Checks

- Every claim has evidence or an explicit assumption label.
- No slide carries two ideas.
- The ask is explicit, sized, and dated.
- Slide count matches the agreed limit.
- Numbers in the deck match the source by an executed recount.

## Output

- `docs/design/pitch.md` with slide number, assertion title, bullets, evidence, notes.
- A PPTX only when a free local library is confirmed present.

## Failure and refusal

- PPTX rendering needs python-pptx or another user-approved free tool. If absent, deliver the markdown deck and the gate message.
- Evidence missing for a key claim: label it unproven and say what would prove it. Never invent traction.
