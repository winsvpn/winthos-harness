---
name: orig-architecture-visualization-architecture-communicator
description: Explain a system to one named audience at the depth their decision needs. Use when the user asks to present architecture to stakeholders, executives, or a non-technical audience.
---

# Stakeholder architecture communication

**Purpose.** Make one audience able to make one decision, using one diagram.

## When to use

- Architecture must be explained to people who did not build it.
- The user asks for a stakeholder, executive, or customer-facing explanation.
- Do not use for engineering detail. Use the C4 or system model skills.

## Inputs

- The audience, their role, and the decision they must make.
- A verified system model or exploration doc.

## Method

1. Name the audience and the decision in one line each.
2. Pick one message. Everything else is supporting detail.
3. Choose the view: context, container, flow, or deployment. Only one.
4. Strip detail the audience does not need for the decision.
5. Write a one-paragraph narrative in their vocabulary, then the diagram.
6. Add the main risk and the next step you want from them.
7. Rehearse the three questions they will ask and write the answers.

## Checks

- The diagram fits one screen and has at most nine nodes.
- Every box uses a term the audience already knows, or defines it.
- The decision is explicit, not implied.
- No jargon survives without a plain-language gloss.
- Every claim traces to the verified model, not to memory.

## Output

- `docs/arch/communicator.md` with narrative, one Mermaid diagram, risk, next step, and a Q&A list.
- A one-line statement of audience and decision at the top.

## Failure and refusal

- Audience unknown: ask. A generic diagram for everyone helps nobody.
- The model is unverified: label the explanation as a hypothesis and list what must be confirmed.
