---
name: codex-prompt-engineering
description: Use when writing a Codex prompt for diagnosis, review, adversarial analysis, research, or implementation. Builds compact XML contracts for stable output without overriding the locally configured model or provider.
---

# Codex Prompt Engineering

Write prompts for Codex like an operator defining a contract, not like a collaborator making a vague invitation. Keep prompts compact and block-structured. Define the task, output contract, completion policy, grounding rules, safety boundary, and verification requirement as needed.

## Default structure

```xml
<task>
Describe the concrete job, relevant repository or failure context, and expected end state.
</task>

<structured_output_contract>
Define the exact output shape, ordering, and level of detail.
</structured_output_contract>

<verification_loop>
Before finalizing, verify the result against the requirements, changed files, and tool outputs. Correct any failed checks before stopping.
</verification_loop>
```

## Add constraints by task type

- Diagnosis or implementation: add `completeness_contract`, `verification_loop`, and `missing_context_gating`.
- Review or adversarial review: add `grounding_rules`, `structured_output_contract`, and `dig_deeper_nudge`.
- Research or recommendation: add `research_mode` and `citation_rules`.
- Writable work: add `action_safety` to constrain scope and prevent unrelated refactors.

## Important rules

- Give each Codex run one clear task.
- Define what completion means instead of asking Codex to guess.
- Stop for missing input only when it changes correctness, safety, or an irreversible action.
- Require evidence for review findings and label inferences as inferences.
- Improve the prompt contract before increasing reasoning effort.
- Do not pass `model` by default. Let the local Codex configuration select the provider and model.

## Reusable blocks

Use the references in this Skill directory for complete blocks, task recipes, and anti-patterns:

- `prompt-blocks.md`
- `codex-prompt-recipes.md`
- `codex-prompt-antipatterns.md`
