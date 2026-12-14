---
name: orig-product-design-extract
description: Extract a role-based design token set from existing styles or screens, with clustering and a mapping table. Use when the user asks for design tokens, token extraction, or to turn hardcoded styles into a system.
---

# Design token extraction

**Purpose.** Pull a consistent, role-named token set out of what already exists.

## When to use

- Styles are hardcoded and inconsistent across screens.
- The user asks for design tokens or a token audit.
- Do not invent tokens for surfaces you cannot inspect. Mark them missing.

## Inputs

- Stylesheets, component source, theme files, or screenshots the user supplies.
- The intended token categories and any naming convention.

## Method

1. Scan the sources and collect raw color, type, space, radius, shadow, and motion values.
2. Record the file and line for every raw value.
3. Cluster near-duplicates with a stated tolerance. Run the clustering as a script.
4. Name tokens by role, not by value. Example: surface raised, not gray 200.
5. Map every raw value to a token, or flag it as a documented exception.
6. Emit JSON plus CSS custom properties from the same token list.
7. Check contrast for the semantic foreground and background pairs.

## Checks

- Clusters come from an executed count, not from eyeballing.
- Every raw value is mapped or flagged. No silent drops.
- Token names are role-based and unique.
- The JSON parses and the CSS variables resolve.
- Contrast pairs meet the stated level, with numbers shown.

## Output

- `docs/design/tokens.json`, `docs/design/tokens.css`, and `extract.md` with the mapping table.
- The clustering script and its tolerance, recorded for reproducibility.

## Failure and refusal

- Source unreadable: stop, name the missing artifact, and never invent token values.
- Two sources disagree on a value: record both, flag the conflict, and ask for a ruling.
