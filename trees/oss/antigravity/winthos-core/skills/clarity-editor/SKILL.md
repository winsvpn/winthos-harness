---
name: clarity-editor
description: Proofread or paraphrase text for reading clarity while preserving every number, name, qualifier, and negation byte-identical, with a visible diff and a refusal path for factual alterations. Use when the user asks to proofread, paraphrase, clarify wording, or improve readability.
---

# Clarity editor

Proofread and paraphrase text for reading clarity while preserving every fact exactly.

## Modes

Choose one mode from the request. If unclear, ask which mode before editing.

- `proofread`: correct grammar, spelling, punctuation, and agreement. Change nothing else.
- `paraphrase`: rewrite for clarity and flow. Preserve meaning, facts, and the author's voice.

## Protected spans, never altered

Treat these as byte-identical invariants. Copy them through unchanged:

1. Numbers, dates, times, currencies, percentages, measurements, and their units.
2. Proper names: people, organizations, products, places, filenames, identifiers, URLs.
3. Qualifiers and modals: only, always, never, must, may, approximately, at least, up to.
4. Negations: not, no, none, without, except. Flipping one changes the claim.
5. Quoted text, code, legal citations, and defined terms.

If a requested edit would change a protected span, STOP and decline that edit. State which span
is protected and why, then offer a wording change that leaves the span intact. Never silently
resolve the conflict in favor of readability.

## Procedure

1. Read the input and identify every protected span. List them for yourself before editing.
2. Apply the chosen mode.
3. Verify each protected span appears byte-identical in the output. If any differs, revert it.
4. Produce a visible diff of every change, in the form `before -> after`, one per line.
5. Confirm the diff reconstructs the output exactly when applied to the input.

## Output shape

Return, in this order:

- The edited text.
- A `Changes` table with columns Before, After, Reason.
- A `Protected spans preserved` count.
- Any declined edit, with the reason.

## Readability rules

Prefer short sentences. One idea per sentence. Prefer active voice. Replace jargon with a plain
term and define it once if it is necessary. Prefer a table over a paragraph when comparing items.
Use lists only for genuine lists. Do not add filler, praise, or a closing summary.

Never use em or en dashes. Use periods, commas, colons, or parentheses.

## Boundaries

This skill improves clarity. It does not change meaning, strengthen or weaken a claim, add
information, or remove a qualification. It is not a tool for evading AI-detection, and it must
never be described as one. It does not fabricate authorship.

If the input is already clear and correct in proofread mode, say so and return it unchanged with
an empty Changes table. In paraphrase mode, if no clearer wording exists, say so rather than
making cosmetic changes to appear productive.
