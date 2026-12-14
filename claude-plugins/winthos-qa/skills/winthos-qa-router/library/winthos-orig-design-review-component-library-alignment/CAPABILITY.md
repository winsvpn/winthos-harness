---
name: orig-design-review-component-library-alignment
description: Check that new UI uses the shared component library instead of one-off copies, and propose exact replacements. Use when the user asks about component reuse, library alignment, or duplicate UI components.
---

# Component library alignment

**Purpose.** Stop the library from being forked one screen at a time.

## When to use

- New UI introduces components that may already exist.
- The user asks about reuse, duplication, or library drift.
- Do not force a library component when it genuinely cannot express the case.

## Inputs

- The library's public components, props, and tokens.
- The new or changed component source.

## Method

1. Read the library's public surface: components, props, variants, and tokens.
2. List the components introduced or changed in the change set.
3. Match each against the library by behavior and API, not by name similarity.
4. Flag duplicates, prop drift, and places where tokens were bypassed.
5. Propose the library-based replacement as an exact diff.
6. Where the library genuinely lacks a case, write a library request instead of a fork.
7. Re-check that the replacement preserves behavior and accessibility.

## Checks

- Every flagged item cites both the new code and the library component.
- Replacements preserve behavior, states, and accessible names.
- Genuine gaps are listed as library requests with a proposed API.
- Token bypass is flagged with the exact raw value and its token equivalent.
- No silent fork is left in the change set.

## Output

- `docs/review/component-alignment.md` with a mapping table and exact replacement diffs.
- Table columns: new component, library match, verdict, replacement, gap request.

## Failure and refusal

- Library source unavailable: report the blocker and review only against the documented API, labeled as such.
- A replacement would change behavior: stop and ask. Do not trade function for consistency.
