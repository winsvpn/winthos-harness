# Security policy (Winthos Harness 0.2.130)

Build `26a71927a17c1d06`. This document describes the shipped gating model, the
immutable sensitive-path guards, the opt-in owner hardening, and the paid-gated
exclusion policy. It is descriptive; it grants no permission.

## Gating model: offensive and live-action fail-closed

The bundle ships a deterministic PreToolUse gate, `winthos-gate`, in every
emitted host tree (`trees/oss/<host>/winthos-core/bin/winthos-gate`; mcode
partitions it under `winthos-core-1/bin/`). It gates offensive and live-mode
tool calls. **Wiring is not uniform:** a `PreToolUse` hook invoking the gate is
wired only in the Claude and Codex `hooks/hooks.json`. Antigravity ships the
gate (with its `block` / `force_ask` output contract) but its `hooks.json`
wires only `PostToolUse` / `Stop` (`winthos-hook`), so no `PreToolUse` gate hook
is active there. The mcode, muse, qoder, and zcode hook files likewise wire
only `winthos-hook` (post-write / stop); cursor and opencode ship the gate
binary with no hooks file. On hosts without a wired gate hook, rely on the
host's own approval controls.

- **Per-run target and authorization.** The conduct core requires an explicit
  per-run target and authorization for any offensive or live-action capability.
  Routing never grants permission. In a normal (prompting) session Claude
  returns an **ask** decision: "confirm the exact target and authorization for
  this run," and the host's human approval step is the authorization gate.
  Antigravity's contract returns `force_ask` in prompting mode when the gate is
  invoked, but no `PreToolUse` hook invokes it there (see above). Codex emits
  `{}` (no decision) outside full-access, so no prompting-mode ask is produced
  on Codex.
- **Full-access sessions fail closed.** Full access is chosen per session, so an
  argv wrapper cannot enforce user origin. When the hook payload reports a
  full-access mode (for example bypassPermissions, yolo, full-access,
  dangerously-skip-permissions, auto, dontask), the gate **denies/blocks**
  offensive and live-mode calls, because no human approval gate can be
  presented. The reason instructs the user to re-run in a mode that prompts.
- **Gated classes.** Offensive tools (strix, redamon, shannon, pentestgpt,
  artex, garak, pyrit, promptfoo); nuclei with a target flag; cloud CLIs (aws,
  gcloud, az, kubectl, doctl); GUI-automation / sensitive-control tools
  (winthos-computer-use, playwright, cliclick, xdotool, ydotool, pyautogui,
  pynput, screencapture, and related launchers); live-mode flags (`--mode live`,
  `--live`, `--real-money`, `--mainnet`, `--production`, `--no-dry-run`,
  `--dry-run=false`, and equivalents); and the `winthos-offensive-run` /
  `winthos-gated-run` wrappers. Inline code, shell compounds, heredocs, env
  assignments, and execution wrappers are normalized before classification.
- **Host output contracts (verified against the shipped gate source).** Claude:
  PreToolUse `permissionDecision` deny (full-access) / ask (otherwise); wired in
  `hooks/hooks.json`. Antigravity: `block` (full-access) / `force_ask`
  (otherwise); contract present in the shipped gate but not wired to a
  `PreToolUse` hook. Codex: `block` in full-access only; outside full-access the
  gate emits `{}` (no decision); wired in `hooks/hooks.json`. **Other hosts are
  UNVERIFIED**: the gate emits no decision for them and the domain stays
  UNSUPPORTED there (it does not invent a decision schema).
- **Fail-closed errors.** On any internal error or deadline, the gate denies
  (Claude) or blocks (Antigravity, Codex) the gated call on supported hosts.
  Empty/oversized/non-object payloads are rejected. The MCP launcher
  `winthos-computer-use-mcp-launch` fails closed (rc=2) on a missing manifest,
  unknown server, or unopted override.

## Immutable generic sensitive-path guards

The gate carries an inline, immutable master regex (`SENSITIVE_PATH`) plus
home-relative probes (`HOME_SENSITIVE_PROBES`) that guard generic credential
locations regardless of owner config:

- `~/.ssh`, `~/.aws`, `~/.gnupg` (and `$HOME` / `/Users/<user>` / `/home/<user>`
  / `/root` equivalents).
- `~/.ssh/id_*`, `~/.ssh/config`, `~/.ssh/authorized_keys`.
- `~/.aws/credentials`, `~/.aws/config`.
- `/etc/passwd`, `/etc/master.passwd`, `/etc/shadow`, `/etc/gshadow`,
  `/etc/sudoers` (including `/private/etc` aliases).

Path text is normalized (quote/parameter expansion, brace expansion,
single-char bracket collapse, `file:` URI extraction, relative-to-home
resolution) before matching. Pathological wildcard tokens fail closed. These
built-in guards are **immutable**: owner config can only add independent
compiled guards alongside them; it can never splice into, break out of, or
weaken the master regex. Verified under hostile configs (bad JSON, invalid or
breakout regex, non-UTF-8, symlink, world-writable, oversize) and unopted env
override: the built-in guards stay fully in force.

## Opt-in owner config hardening

Owner-specific protections are not hardcoded in the distributed edition. They
load optionally at runtime from a local user config so the shipped source
carries no owner memory-store names:

- Path: `~/.config/winthos/gate-sensitive.json`.
- Keys: `sensitive_path_regexes` (extra independent guards),
  `home_sensitive_probes` (extra home-relative dir/file probes),
  `memory_stems` (owner memory-store filename stems for wildcard matching).
- **Fail-closed load.** The file is opened with `O_NOFOLLOW` through pinned
  directory descriptors (symlink parents rejected); it must be a regular file
  owned by root or the effective uid, with no group/other write bit, and at most
  64 KiB. Any violation or parse error yields `{}`, so the built-in guards stay
  fully in force and import never crashes. An invalid individual pattern is
  dropped independently; it can neither crash import nor disable a built-in
  guard.
- **Env override is opt-in.** `WINTHOS_GATE_SENSITIVE_CONFIG` is honored only
  when `WINTHOS_GATE_SENSITIVE_CONFIG_OPTIN=1`, so a stray or host-set variable
  cannot redirect the gate to an attacker-chosen file.

This hardening is additive and optional. The bundle is safe-by-default without
any owner config.

## Paid-gated exclusion policy

- 71 paid/account-gated capabilities are excluded (`catalog/paid-excluded.json`)
  and ship nothing. Excluded Winthos wrappers (`winthos-open-seo`,
  `winthos-mcp-gsc`, `winthos-courtlistener`) and paid sub-skills (`agentcore`,
  `vercel-sandbox`) are absent.
- Paid-gated capabilities are never auto-invoked. Tool search never calls a
  paid or account-gated backend. Copied skill text never carries credentials or
  instructs calling a metered service without fresh approval.
- The metered OpenAI image-generation script was removed from
  `copilot-app-impeccable`; paid cloud pointers were removed from
  `qoder-agent-browser`. Modified Apache-2.0 files carry section 4(b) notices.
- The only shipped MCP launchers are local (`winthos-computer-use`,
  `playwright`) in claude/codex/cursor `winthos-qa`. No paid or account-gated
  MCP server ships.

## Privacy

No telemetry, no network calls by the bundle itself, local-only execution. The
distributed allowlist is scrubbed of owner paths, owner identifiers,
memory-store names, workspace/session identifiers, example JWTs, and
credentials. See `PRODUCTION_README.md` (Privacy) and the conduct core.

## Reporting a vulnerability

Report suspected vulnerabilities to: winthosai@gmail.com. Include the bundle
version and build id, the affected file or gate behavior, a minimal
reproduction, and impact. Do not include credentials or private memory in a
report. This is a free, local-only skill bundle; the primary attack surface is
the gate/launcher behavior and any shipped script, not a hosted service.

## Scope and limits

- The gate's output contracts are verified for Claude, Antigravity, and Codex
  only, and a `PreToolUse` gate hook is wired only in Claude and Codex
  `hooks/hooks.json`. Antigravity ships the gate without a wired `PreToolUse`
  hook. On all other hosts the gated domain is UNSUPPORTED (no decision
  emitted, no gate hook wired); rely on the host's own approval controls there.
- Runtime behavioral compliance of a host model with the conduct core is not
  guaranteed by the bundle; the core sets obligations, and the host's mandatory
  safety rules outrank it.
- Review consensus is not deployment approval. Publication requires separate
  owner authorization.