---
name: winthos-security-scan
description: Run Winthos L1 post-write, L2 task-end, and L3 pre-push security scanning with a shared exit contract and snapshot receipts. Use when the user asks to scan code for secrets or vulnerabilities, review a diff for security, or check before pushing.
---

# Winthos security scan

Deterministic local scanning plus in-session semantic review. Three tiers, honestly bounded.

## What this is and is not

This is an original Winthos workflow. It is NOT Qoder's L1/L2/L3 engine and must never be
described as equivalent. Qoder's tiers are model-driven with multi-agent cross-verification.
Here, hooks run deterministic local scanners only, and semantic reasoning runs in the current
session on the session's own model. Cross-file review is LLM reasoning, not sound taint analysis:
it does not exhaustively enumerate paths, and results vary between runs.

## Exit contract, shared by every scanner wrapper

| Exit | Meaning |
|---|---|
| 0 | CLEAN |
| 3 | FINDINGS |
| 2 | zero rules loaded, scanner unusable |
| other | ERROR |

Aggregate multiple scanners as FINDINGS first, then ERROR or INCOMPLETE, then CLEAN. A scanner
error never erases another scanner's finding. Apply the fail-open-on-error rule to the aggregate.

## On Windows

In PowerShell write `winthos-scan.cmd` where this text says `winthos-scan`. It needs Python 3.11 or newer,
and L2 and L3 need Git for Windows. There is no push check: run L3 by hand before a push.
Start it in the project folder, not in your profile folder: a scanner below the current folder is not used.

cmd.exe reads the arguments first, and what it would change is refused with exit 2. So put each path in both
kinds of quotes: `winthos-scan.cmd l1 '"<path>"'`, in a loop `('"' + $_.FullName + '"')`. Write `HEAD~1`, not `HEAD^`.
A file with `^` or `%NAME%` in its name goes only through L2 and L3.

- gitleaks: `winget install --id Gitleaks.Gitleaks -e`, then open a new terminal.
- opengrep: unpack all of `opengrep_windows_x86.zip` from https://github.com/opengrep/opengrep/releases into a folder of its own in the user profile, and add exactly this folder to PATH.

## L1, after a write

When the host actually loads and registers the Winthos core post-write hook, L1 runs `gitleaks dir`
with bundle-controlled trusted configuration and an empty ignore path, so a scanned tree cannot
mute its own scan.

## Hook coverage is delivery-dependent

Shipping a hook file is not evidence that the host loaded or registered it. Until real host-delivered
events are observed, use the manual commands below and report hook coverage as UNVERIFIED.

| Host | Post-write L1 delivery | Stop/session-end L2 continuation |
|---|---|---|
| claude | Generated PostToolUse hook; real delivery UNVERIFIED | Generated Stop continuation; real delivery UNVERIFIED |
| antigravity | Generated PostToolUse hook; CLI registration and real delivery UNVERIFIED | Generated `continue` only for `NO_TOOL_CALL`; real delivery UNVERIFIED |
| qoder | Generated PostToolUse hook; real registration and delivery UNVERIFIED | Stop hook is emitted, but no continuation contract is implemented; run L2 manually |
| zcode | Generated PostToolUse hook; real registration and delivery UNVERIFIED | Stop hook is emitted, but no continuation contract is implemented; run L2 manually |
| codex | Generated PostToolUse hook; real registration and delivery UNVERIFIED | Stop hook is emitted, but no continuation contract is implemented; run L2 manually |
| muse | Native and compatibility hooks are generated; real delivery UNVERIFIED | SessionEnd is emitted, but no continuation contract is implemented; run L2 manually |
| mcode | Generated PostToolUse hook; real registration and delivery UNVERIFIED | Stop hook is emitted, but no continuation contract is implemented; run L2 manually |
| cursor | Installer registration is generated; real registration and delivery UNVERIFIED | NOT_COVERED; run L2 manually |
| opencode | NOT_COVERED: no hook plugin is emitted | NOT_COVERED; run L2 manually |

The stop hook asks for one more round only when it found a new possible secret. What could not be
checked goes to the error output. A user who wants a review after every changed file sets
`WINTHOS_REVIEW_EVERY_CHANGE=1`.

Historical ZCode flat-skill delivery did not register these hooks. Current real ZCode registration is
UNVERIFIED, so do not claim hook-driven L1 or L2 coverage for that delivery.

Manual invocation for a path:

    winthos-scan l1 <path>

Resolve every changed path for multi-file writes. Shell writes (`sed -i`, heredocs, generators)
are not observed by post-write hooks. Report COVERAGE_INCOMPLETE for them rather than implying
they were scanned. L2 and L3 are the backstop.

A post-write hook detects a secret after it was written. It does not prevent the write.

## L2, at task end

Deterministic checks over an explicit comparison ref plus staged, unstaged, and authorized
untracked files:

    winthos-scan l2 --base <ref>

Record the resolved merge-base. Ordinary untracked, renamed, and deleted files are normal scope,
not a reason to report INCOMPLETE. Report INCOMPLETE only for missing comparison history,
unresolvable shallow history, an unavailable reviewer, a timeout, or a failed required check.
Never report CLEAN in those cases.

Then, in this session, review the diff semantically. For each candidate finding, check
reachability, impact, and existing defenses before confirming it. Treat an unconfirmed candidate
as unconfirmed, not as a false positive. unfinished checks stay unfinished.

## L3, before push

The repository git hook runs deterministic checks only and never calls a network model. It
requires explicit per-repository opt-in:

    bin/winthos-prepush-optin

Hook scope comes from the actual pushed ref updates, including new refs, deletions, and non-HEAD
pushes. The forward-push range is `remote_sha..local_sha`.

For a manual local diff, not pushed-ref discovery, use:

    winthos-scan l3 --base <ref>

An in-session deep review is the separate semantic review of the resolved diff in the current
session. `deep` is not an executable scanner mode.

Local git hooks are bypassable with `--no-verify` and are not an unbypassable security boundary.
Say so when reporting coverage.

## Snapshot identity

Every receipt names its snapshot by `tree_sha256`: sha256 of canonical JSON, sorted keys, compact
separators, records sorted by relative POSIX path, each with `path`, content `sha256`, and mode
normalized to `100644` or `100755`. Working-tree bytes and committed blob bytes are distinct when
commit processing changes them. Any source edit invalidates the earlier receipt. Never reuse a
CLEAN result across changed content.

## Reporting

Report each tier separately with its status: CLEAN, FINDINGS, ERROR, INCOMPLETE, NOT_COVERED, or
NOT_RUN. Never present a static fixture pass as evidence that a model review ran. Name the engine,
the data route, the snapshot, the scope, and the timeout for every semantic review.
