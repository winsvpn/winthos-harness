---
name: orig-architecture-visualization-explore
description: Build a verified map of an unfamiliar codebase with file evidence and real commands. Use when the user asks to explore a repo, understand a new codebase, or onboard onto an unknown system.
---

# Codebase exploration

**Purpose.** Produce a map of a repo that every claim of which can be checked against a file.

## When to use

- The codebase is unfamiliar and work must start safely.
- The user asks to explore, understand, or onboard onto a repo.
- Do not describe a system from its name or README alone.

## Inputs

- The repo root and read access.
- The question the exploration must answer, if there is one.

## Method

1. Read the manifest, lockfile, and entry points. Record versions from the lockfile.
2. List top-level modules and write one line of responsibility for each.
3. Trace one representative request or command end to end through real files.
4. Copy the build, test, and run commands from actual scripts, not from memory.
5. Note conventions, shared state, and anything that looks generated.
6. Write the map with a relative file path beside every claim.
7. List what is still unknown and what would resolve it.

## Checks

- Every claim cites a path relative to the repo root.
- Commands are copied from real files and are runnable as written.
- Versions come from the lockfile, not from a manifest range.
- Unknowns are listed explicitly rather than filled with plausible guesses.
- Generated output is identified so nobody edits it by mistake.

## Output

- `docs/arch/explore.md` with a module table, one end-to-end trace, and a command list.
- An unknowns section with the cheapest test for each.

## Failure and refusal

- Repo missing or unreadable: stop and name the blocker.
- A command fails when run: record the failure and the exact error. Do not report it as working.
