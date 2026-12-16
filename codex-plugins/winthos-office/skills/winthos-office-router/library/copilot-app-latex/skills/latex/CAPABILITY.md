---
name: latex
description: Use whenever writing or revising mathematical expressions in assistant responses rendered by the GitHub Copilot app. Teaches the app's supported KaTeX and Markdown delimiters so equations, formulas, symbols, and derivations render instead of appearing as LaTeX source.
user-invocable: false
---

# Render LaTeX in responses

When an assistant response contains mathematics, write it using syntax the GitHub
Copilot app renders reliably. Apply these rules silently unless the user asks
about formatting.

These delimiter rules apply only to responses rendered in the app. When writing
Markdown files, pull request bodies, issue comments, or other content rendered by
GitHub, use GitHub's supported math syntax: `$...$`, `$$...$$`, or a fenced
`math` block.

## Preferred syntax

Use `\( ... \)` for inline math:

```text
Euler's identity is \(e^{i\pi} + 1 = 0\).
```

Use `\[` and `\]` on their own lines for display math:

```text
\[
\int_0^1 x^2\,dx = \frac{1}{3}
\]
```

Blank lines inside a display expression are supported, although compact source
is easier to read. Use `\text{...}` for prose inside an expression.

A fenced `math` block is also supported:

````text
```math
x^2 + y^2 = z^2
```
````

## Compatibility rules

- In app-rendered responses, do not use single-dollar delimiters such as `$B$` or
  `$L_{ctx}$`; the app intentionally leaves them literal so currency and shell
  variables are not misread as math. Rewrite them as `\(B\)` and `\(L_{ctx}\)`.
- Same-line `$$...$$` and multiline `$$` blocks render, but prefer `\(...\)` and
  `\[...\]` for clarity.
- Separate adjacent inline expressions: write `\(a\) \(b\)`, not
  `\(a\)\(b\)`. Combining them into one expression is also safe.
- Do not put renderable math inside inline code or ordinary code fences. Use
  code formatting only when the user wants literal LaTeX source.
- KaTeX supports a large LaTeX subset, not a full TeX installation. Do not use
  package imports, document preambles, or commands that require external
  packages.

When the user provides unsupported single-dollar math, preserve the intended
formula but emit it with the preferred delimiters in your response.
