---
name: orig-better-harness-init
description: Bootstrap a minimal working agent harness for a new project from real files and verified commands. Use when the user asks to bootstrap a harness, initialize project instructions, or set up agent rules for a repo.
---

# Harness bootstrap

**Purpose.** Give a new project a short instruction layer that is true and runnable.

## When to use

- A project has no agent instructions and work is starting.
- The user asks to bootstrap or initialize a harness.
- Do not import a large generic rulebook. Add only what the project needs.

## Inputs

- The repo root and read access.
- The target tool that will load the instructions.

## Method

1. Detect project type, language, and tooling from real manifests and scripts.
2. Write a short project instruction file with build, test, and run commands copied from actual files.
3. Add only the rules this project needs. Keep it under one page.
4. Set the safety floor: no secrets in files, no destructive command without approval.
5. Create the scratch and output layout the project will use.
6. Run each documented command once and record its exit status.
7. Verify the target tool loads the file, or mark that check NOT_RUN.

## Checks

- Every documented command was executed once, with its exit status recorded.
- The instruction file is under one page.
- No script name or path is invented. All were read from real files.
- No credential is written to any file.
- Loading in the target tool is verified or explicitly marked NOT_RUN.

## Output

- The project instruction file, plus `docs/harness/bootstrap.md` with a command receipt table.
- Table columns: command, source file, exit status, note.

## Failure and refusal

- A build or test command fails: report the failure and the exact error. Do not mark the bootstrap complete.
- Tooling absent: name the missing piece and ask before installing anything.
