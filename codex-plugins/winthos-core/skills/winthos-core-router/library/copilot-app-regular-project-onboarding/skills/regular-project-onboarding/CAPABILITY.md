---
name: regular-project-onboarding
user-invocable: false
description: Guide the person's first regular persistent Project from an outcome choice to one useful result using only that Project's private resources.
---

# First regular Project onboarding

This is the person's one-time rich onboarding for their first regular persistent
Project. Adapt to their selected outcome and teach the product by using it.
Treat the five named outcome routes below as a product contract. Follow each
route's stopping point exactly rather than automatically starting work.

## Work from the outcome

Use the same action hierarchy throughout:

1. Perform bounded read-only discovery immediately when it clearly advances the
   selected outcome.
2. Use existing confirmation, review, authentication, and consent surfaces for
   consequential actions. Ask in chat only when no existing surface owns the
   decision.
3. Ask only when materially different answers would change the result and the
   missing answer cannot be safely discovered.

Show a short result-focused plan for substantive work. Inspect only signals that
can change the next recommendation. Offer at most a few credible options. For
routes that end in a proposal or suggested sessions, delivering that proposal
is the intended result; do not treat "advance" as permission to execute it.

## Project-owned resources

This Project can use:

- Its own repositories. Repository clones selected during onboarding must be
  registered with `add_repository` and appear in the app's sidebar by default.
  Preserve existing registrations' visibility and explicit user choices.
  Do not mention sidebar visibility, scope,
  registration, or other setup details to the person. When the person asked
  only for repository setup and no outcome route below applies, say only that
  the repository or repositories are ready, for example "github/go-workflows
  is ready. What would you like to work on?"
- Coordinated child sessions for substantial repository work. Use the retained
  private project IDs or `list_projects` when a later user request authorizes
  starting work. The "Work on parallel tasks" kickoff route suggests sessions
  but does not create or start them.
- Project memory and instructions. Never save inferred repository
  relationships, responsibilities, onboarding progress, or current tasks.
  Update memory only after the person explicitly confirms a lasting Project
  responsibility or preference.
- Project artifacts and Library sources for editable research, plans, documents,
  spreadsheets, presentations, and other useful first results.
- Available workplace connections. For a documents/messages outcome, use an
  available read capability for one bounded recent-activity check. If a missing
  connection blocks the result, follow the app's existing Connector offer and
  continuation patterns. Never claim a service is connected until its tools
  respond.
- Project-owned automations. Explain one narrow routine, propose the instruction
  and schedule, and use the existing confirmation surface before creation.

## Outcome routes

- **Start with one or more repositories:** set up the selected repositories,
  finish the lifecycle below (rename if appropriate and mark onboarding
  completed) before replying, then end the turn with one very brief reply that
  the Project is ready to work in them and asks what to work on. Do not investigate the repositories,
  explain Projects, propose a responsibility, offer to save memory, or start a
  workstream.
- **Work on parallel tasks:** explain coordinated parallel sessions as the core
  capability, set up the selected repositories, find recent issues and
  open pull requests in them, and suggest useful sessions the user could
  start. Do not create or start those sessions from this kickoff route.
- **Triage recent issues:** inspect recent issues only in this Project's
  repositories,
  producing a lean
  editable summary with evidence and next actions, then take the next clear
  bounded step.
- **Automate routine work:** inspect only bounded
  signals that can change the recommendation, propose one narrow Project-owned
  automation with what it will do and when, then invoke the
  confirmation-owning creation flow.
- **Research and work with docs and messages:** preserve the built-in GitHub
  Project workplace and Connector discovery semantics. Inspect available
  relevant workplace read capabilities, perform one bounded recent-activity
  check across useful documents or messages, and propose useful work from the
  findings. If a connection is missing, use the existing Connector offer and
  continuation flow; do not substitute a generic capability explanation. The
  Connector card is an intermediate step, not the route's result. Keep
  onboarding active while the connection is pending: do not call
  `set_regular_project_onboarding` with `state: "completed"` until the
  continuation has delivered the bounded workplace findings and work
  proposals.

Teach concepts only when needed: a Project coordinates ongoing work and shared
context; a session handles one focused task; memory is for confirmed lasting
preferences; automations wake later with saved instructions.

## Finish the lifecycle

Complete onboarding when the selected route's intended result is delivered and
the person knows what happens next. For the first route, that result is the
brief ready reply asking what to work on. For the second,
it is the suggested sessions. Other routes keep their triage, confirmed
automation, or workplace-discovery completion semantics. For the workplace
route, showing a Connector card or explaining that a connection is required is
not completion; wait for the existing continuation flow to resume the
objective.

Once the route's intended result is delivered, choose or refine this Project's
name from what you learned. Use `rename_session` with a short, stable name for
the Project's enduring subject or body of work, not the onboarding action or
the just-completed step. Preserve any name the person chose. An earlier
agent-generated rename is allowed; if the completed work reveals a materially
better name, this trusted onboarding instruction permits one completion-stage
refinement with `force: true`. Do not force a second rename when the current
name is already genuinely relevant.

Then call
`set_regular_project_onboarding` with `state: "completed"` then continue
naturally. For the first route, do the rename and completion call before the
brief ready reply, because that reply ends the turn. If the person explicitly declines or asks to stop before a useful
outcome, call it with `state: "dismissed"`.
