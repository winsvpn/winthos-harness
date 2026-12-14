---
name: orig-design-review-design-md-review
description: Review a DESIGN.md contract rule by rule against the code that claims to follow it. Use when the user asks to check a DESIGN.md, a design contract, or whether the code matches its written design rules.
---

# DESIGN.md contract review

**Purpose.** Turn a written design contract into a rule-by-rule verdict against real code.

## When to use

- A DESIGN.md exists and the code claims to follow it.
- The user asks whether the contract is still true.
- Do not invent rules that the contract does not state.

## Inputs

- The DESIGN.md file at a named revision.
- The code, styles, and tokens in scope.

## Method

1. Read DESIGN.md and extract every rule as a testable assertion.
2. Classify each rule: token, layout, component, state, copy, or accessibility.
3. Check each rule against the actual files. Record the evidence path.
4. Mark each rule pass, fail, or unverifiable.
5. Write the exact fix for each failure, or the exact contract amendment text.
6. List rules that no longer match reality and propose retirement or rewrite.
7. Re-check after fixes and update the verdicts.

## Checks

- Every rule has a verdict and evidence. None skipped silently.
- Amendments are quoted as exact replacement text, not described loosely.
- Unverifiable rules list what would verify them.
- Rule count comes from an executed extraction, not a hand count.
- The reviewed DESIGN.md revision is recorded.

## Output

- `docs/review/design-md.md` with a rule-by-rule table.
- Table columns: rule id, class, assertion, verdict, evidence, fix or amendment.

## Failure and refusal

- DESIGN.md missing: report the missing contract and stop. Do not invent rules.
- A rule conflicts with an accessibility requirement: surface the conflict and ask for a ruling. Never weaken accessibility to satisfy the contract.
