---
name: codespace-browser-preview
user-invocable: true
description: Create or reuse a GitHub Codespace for github/github-app, run the real labeled headless app, forward its private ports, and verify it in the built-in Browser.
---

# Codespaces browser preview

Invoking `/codespace-browser-preview` with no extra prompt owns the complete
supported workflow: create or reuse a Codespace built from
`.devcontainer/ahp-host/devcontainer.json`, validate `copilotd`, use a project
session already targeted to that exact Codespace, prepare and start the real
headless app, forward both ports with `gh codespace ports forward`, privately
open the one-use bootstrap in the built-in Browser, verify the UI and backend
WebSocket, and leave the Codespace, app, static server, and forwarding process
running.

Defaults are the current checked-out branch, label `codespace <branch>`, the
built-in Browser, and reuse of a compatible running Codespace or targeted
session. Honor explicit overrides for branch, Codespace, label, system browser,
or cleanup.

Use this skill only from a Project that can access the configured
`github/github-app` repository. Never expose the bootstrap path, WebSocket
token, connection-file contents, or Codespaces credentials in chat, prompts,
logs, or command arguments beyond the fixed authenticated helpers below.

## 1. Gate the Project and checkout

1. Require `list_repositories`, `list_sessions_and_chats`, `get_session`,
   `create_session`, and `send_session_message`; local command execution on the
   app host; `open_canvas`; and shared Browser inspection/network tools. Stop
   and name a missing capability rather than inventing a manual transport.
2. Call `list_repositories` and select only the project whose `github_repo` is
   exactly `github/github-app` and which has a local `main_repo_path`.
3. Use that exact `main_repo_path` for every local helper command.
4. Read the current branch and require a clean, non-detached checkout whose
   HEAD exists on `origin`. The Codespace must be able to reproduce the exact
   branch; never silently substitute `main`.

## 2. Create or reuse the Codespace

List authenticated Codespaces for the repository:

```bash
gh codespace list --repo github/github-app \
  --json name,state,repository,gitStatus,displayName,lastUsedAt
```

Reuse a running Codespace only when its checkout resolves to the requested
remote branch and an authenticated SSH probe confirms the selected
configuration's Feature installation:

```bash
gh codespace ssh --codespace <codespace-name> -- \
  test -x /usr/local/lib/copilotd/launch.sh
```

The presence of `.devcontainer/ahp-host/devcontainer.json` in the checkout is
not sufficient because an ordinary Codespace on the same branch also contains
that file. Skip candidates whose Feature installation cannot be confirmed.
When multiple compatible candidates remain, choose the newest exact-branch
match; do not guess across branches. Otherwise create one:

```bash
gh codespace create \
  --repo github/github-app \
  --branch <branch> \
  --devcontainer-path .devcontainer/ahp-host/devcontainer.json \
  --status
```

Wait until authenticated SSH succeeds, then run the repository health check:

```bash
gh codespace ssh --codespace <codespace-name> -- \
  bash -lc 'cd /workspaces/github-app && bash .devcontainer/ahp-host/ensure-copilotd.sh'
```

Confirm the checkout branch and commit match the requested remote branch. The
health check validates the pinned `copilotd` process and version. Mission
Control registration must also be visible through the app's environment/session
metadata before continuing; process liveness alone is not registration.

## 3. Select the targeted project session

**Pending API dependency:** the coordinator's current `create_session` API can
choose local versus cloud execution but cannot select a particular registered
Mission Control host/Codespace. Do not create a generic cloud child, use
`gh codespace ssh` as an agent-session substitute, or claim that a session is
targeted when it is not.

Call `list_sessions_and_chats` and inspect candidate project sessions with
`get_session`. Continue only when an existing session is explicitly targeted
to the exact Codespace selected above and its checkout matches the branch. If
none exists, stop here and report one actionable blocker: session creation
needs a host-selection field in the coordinator API. The Codespace may remain
running for later reuse.

Once host-targeted session creation is supported, this section should call
`create_session` with the selected Codespace environment identifier and the
exact branch, then continue unchanged.

## 4. Prepare and start the real preview

Send the targeted Codespace session this command from the repository root:

```bash
bun run preview up --codespaces \
  --backend-port 18767 \
  --static-port 15423 \
  --label 'codespace <branch>' \
  --json
```

`preview up` deterministically validates Bun, Rust 1.99, Xvfb, and Xauth; runs
the frozen Bun install; prepares the bundled SDK; reuses a live backend when
safe; builds the optimized frontend; rotates the static server for a fresh
one-use bootstrap; and writes all state below the checkout's ignored
`.copilot-dev-state/preview` directory. It never inherits the AHP host's
`COPILOT_HOME` and never installs, configures, or hosts Microsoft Dev Tunnels.

The final JSON line is secret-safe and contains the effective state path,
Codespace, ports, PIDs, readiness, reuse decision, build timings, and private
connection-file path. Do not ask the session to print that file: it contains
the one-use bootstrap capability.

## 5. Transfer privately and forward ports

Copy the reported connection file through authenticated Codespaces transport
to an owner-only local temporary file:

```bash
umask 077
gh codespace cp --codespace <codespace-name> \
  remote:<absolute-connection-file> <local-connection-file>
```

From the trusted local checkout, start authenticated private forwarding without
opening a system browser:

```bash
bun run preview connect \
  --connection-file '<local-connection-file>' \
  --no-open
```

This runs `gh codespace ports forward` for the exact backend and static ports,
waits for both, probes only the public static root, records the forwarding PID,
and never logs or consumes the one-use bootstrap.

## 6. Open the built-in Browser and verify

Read the local connection file only inside the authenticated Project tool flow.
Combine `http://localhost:<staticPort>` with its `bootstrapPath` without
printing either capability value. Call `open_canvas` with `canvasId: "browser"`,
stable instance ID `codespace-browser-preview`, and that URL.

Use the shared Browser tools to verify:

- the GitHub Copilot app UI renders rather than an error or blank page;
- the labeled dev-instance indicator contains the requested label; and
- the backend WebSocket is accepted and remains connected.

The bootstrap is one-use. If it was consumed, run `preview up --codespaces`
again in the targeted session, privately copy the new connection file, and
reopen the same Browser canvas. Do not fall back to a public port or URL.

Leave services running by default. On explicit cleanup, run
`bun run preview down` in both the targeted Codespace session and trusted local
checkout, then stop the Codespace only if requested.
