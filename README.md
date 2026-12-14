# Winthos Harness

One cross-IDE plugin family: capability routers, free local skills, and a
merged conduct core. Version 0.2.120, build `26a71927a17c1d06`.

## Install from the public marketplace

Claude Code:

```
claude plugin marketplace add winsvpn/winthos-harness
claude plugin install winthos-core@winthos-oss --scope user
```

Codex:

```
codex plugin marketplace add winsvpn/winthos-harness
codex plugin add winthos-core@winthos-oss
```

Replace `winthos-core` with any plugin listed in the root marketplace manifests
(`.claude-plugin/marketplace.json` for Claude Code,
`.agents/plugins/marketplace.json` for Codex); plugin sources resolve into
`claude-plugins/` and `codex-plugins/`.

Other hosts (Gemini CLI, Qoder, Grok, Cursor, Muse, mcode, Antigravity, ZCode,
OpenCode, Continue, Copilot) install from the full-bundle release asset
`winthos-harness-0.2.120-full.zip` on GitHub release `v0.2.120`, which carries
the root `skills/`, all 9 `trees/oss/` host trees, and `gemini-extension.json`.
The full distribution guide and local per-IDE install forms follow.

---

# Winthos Harness 0.2.120: production readme

Build `26a71927a17c1d06`. This document is the distribution-facing guide for
installing and operating the Winthos Harness bundle. It adds no capability; it
describes what ships, how to install it per IDE, and how it behaves.

## What it is

Winthos Harness is one cross-IDE plugin family that merges a conduct core,
capability routers, and free local skills so a supported IDE gets the same
behavior without the user naming a skill. A router selects a capability; the
conduct core governs conduct. Routing never grants permission.

Delivery surfaces (one build, two public faces):

- **Public repository** `winsvpn/winthos-harness`, branch `main`: the
  marketplace surface for Claude Code and Codex plus shared metadata.
  - Root marketplace manifests `.claude-plugin/marketplace.json` (Claude Code)
    and `.agents/plugins/marketplace.json` (Codex), name `winthos-oss`, with
    plugin sources `./claude-plugins/<name>` and `./codex-plugins/<name>`. These
    are what `claude/codex plugin marketplace add winsvpn/winthos-harness` reads.
  - `claude-plugins/` and `codex-plugins/`: self-contained plugin dirs (each also
    carries its own subfolder marketplace manifest).
  - `catalog/`: `registry.public.json` (578 entries), `copy-list.public.json`
    (269 entries), `paid-excluded.json` (71 excluded paid/account-gated entries).
  - `CONDUCT_CORE.md`, `THIRD_PARTY_NOTICES.md`, `licenses/` (149 third-party
    capabilities), `install/INSTALL_MATRIX.md`, `checksums/checksums.sha256`,
    and the production docs (`README.md`, `PRODUCTION_README.md`, `SECURITY.md`,
    `CHANGELOG.md`, `PUBLIC_RELEASE_NOTES.md`, `LICENSE`).
- **Full-bundle release asset** `winthos-harness-0.2.120-full.zip`, attached to
  GitHub release `v0.2.120`: the complete distributed allowlist. Adds the root
  `skills/` (38 skill directories: Winthos routers, Winthos tool skills, 6
  promoted Winthos-original `orig-*` skills, and copied free third-party skills;
  the other 65 Winthos-original reimplementations ship as `winthos-orig-*`
  directories under the router `library/` dirs, 71 total), `trees/oss/` for all
  9 hosts (antigravity, claude, codex, cursor, mcode, muse, opencode, qoder,
  zcode), `commands/`, `.qoder-plugin/`, and
  `gemini-extension.json`. Hosts other than Claude Code and Codex install from
  this asset. The conduct core is also delivered as the on-demand skill
  `skills/winthos-conduct-core/SKILL.md`.

The repository keeps the two marketplace subfolders plus the root marketplace
manifests so the Claude directory archive-size validation passes (the full
9-host tree exceeds the download limit). No capability is dropped: the full
bundle is preserved byte-for-byte in the release asset and in git history.

Internal-only artifacts (never shipped): `INTERNAL_REFERENCES.md`,
`AUTHORING_CONTRACT.md`, `catalog/registry.json`, `catalog/final-copy-list.json`,
`originals/`, `vendored/`, `receipts/`, and the build scripts.

## Free-only policy

- Only free, local, license-clean capabilities ship. The copy-list excludes any
  metered, paid-plan, or account-gated backend.
- 71 paid/account-gated capabilities are excluded (`catalog/paid-excluded.json`)
  and ship nothing. Excluded Winthos wrappers (`winthos-open-seo`,
  `winthos-mcp-gsc`, `winthos-courtlistener`) and paid sub-skills (`agentcore`,
  `vercel-sandbox`) are absent.
- The metered OpenAI image-generation script was removed from
  `copilot-app-impeccable`; paid cloud pointers were removed from
  `qoder-agent-browser`. Each modified Apache-2.0 file carries a section 4(b)
  notice (see `LICENSE` and `THIRD_PARTY_NOTICES.md`).
- Paid-gated capabilities are never auto-invoked. Tool search never calls a
  paid or account-gated backend. If a task needs a gated backend, the router
  reports the gate or routes to a free local alternative.
- Third-party components keep their upstream licenses (see `licenses/` and
  `THIRD_PARTY_NOTICES.md`). Winthos-original content is MIT (see `LICENSE`).

## Install per IDE (verified native forms)

Two routes. Claude Code and Codex install straight from the public repository
(no download):

```
claude plugin marketplace add winsvpn/winthos-harness
codex plugin marketplace add winsvpn/winthos-harness
```

Every other host installs from the full-bundle release asset: download
`winthos-harness-0.2.120-full.zip` from GitHub release `v0.2.120`, extract it,
and replace `<release>` below with the extracted directory (Claude Code and
Codex may also use the extracted `trees/oss/claude` and `trees/oss/codex`).
Commands below are the native forms observed during local install verification
(2026-12-13/14). Registration is CLI-mediated where the host requires it; no
installer binary ships. Back up any host config before editing it.

Marketplace-based hosts (register the host tree as a local marketplace, then
install each plugin listed in its marketplace manifest):

- **Claude Code**
  - `claude plugin marketplace add <release>/trees/oss/claude --scope user`
  - `claude plugin install <name>@winthos-oss --scope user` (for each plugin in
    `.claude-plugin/marketplace.json`).
- **Codex (OpenAI)**
  - `codex plugin marketplace add <release>/trees/oss/codex`
  - `codex plugin add <name>@winthos-oss` (for each plugin in
    `.agents/plugins/marketplace.json`).
- **ZCode**
  - `zcode plugins marketplace add <release>/trees/oss/zcode`
  - `zcode plugins install <name>@winthos-oss` (for each plugin in
    `marketplace.json`).

Local-path / local-dir hosts:

- **Qoder**: `qodercli plugins install <release> --scope user`
  (release root `.qoder-plugin/plugin.json` declares `winthos-harness` 0.2.120
  with `skills ./skills/` and `commands ./commands/`).
- **Grok**: `grok plugin install <local portable dir> --trust`. No `portable/`
  directory ships in the bundle; assemble one locally: create a directory,
  copy the release root `skills/` (38 skill dirs) into it as `skills/`, and add
  a `.grok-plugin/plugin.json` manifest (name `winthos-harness`, version
  0.2.120, skills pointing at `./skills/`). Grok also accepts a
  `.claude-plugin/plugin.json` manifest; any plugin dir's manifest (for example
  `claude-plugins/winthos-core/.claude-plugin/plugin.json`) can serve as a
  template.
- **Gemini CLI**: `gemini extensions install <local portable dir>`. No
  `portable/` directory ships in the bundle; assemble one locally: create a
  directory, copy the release root `skills/` (38 skill dirs) into it as
  `skills/`, and add a `gemini-extension.json` manifest (name `winthos-harness`,
  version 0.2.120) referencing the skills. The installer asks trust questions;
  answer them interactively.
- **Muse**: `muse plugins install <release>/trees/oss/muse/<domain> --scope user`
  (each emitted domain dir carries `.muse-plugin/plugin.json`).
- **Copilot**: `copilot plugin install <local portable dir>`
  (portable plugin: `plugin.json` + 38 skills; local-directory install).
- **MiniMax Code (mcode)**: physical local plugin directory. mcode 0.8.7 has no
  working marketplace and rejects a symlinked plugin root. Create a physical
  `~/.mcode-data/plugins/` and copy the 14 emitted `trees/oss/mcode` packages
  (`winthos-core-1..5` plus domains, each with `.minimax-plugin/plugin.json`).
  `mcode plugin list` then reports them enabled.
- **Antigravity**: `agy plugin install <release>/trees/oss/antigravity/<domain>`
  per domain dir, then `agy plugin enable <name>` (installs land disabled).
- **Cursor**: the bundle emits `trees/oss/cursor` with 10 plugin dirs (each
  carries `.cursor-plugin/plugin.json`); `winthos-qa` also carries `.mcp.json`
  for the local MCP launchers. Install form: plugin-dir install plus
  `.mcp.json` merge (owner-run); the Cursor CLI plugin form is NOT_RUN (not
  probed; see `install/INSTALL_MATRIX.md`). Local-verification note, specific
  to the Grok-build Cursor on the verification machine: that `Cursor.app` was
  a Grok build (3.34.14) whose `cursor agent` is the Grok TUI and shares the
  Grok plugin registry, so the Grok portable install covered that Cursor slot
  (verified with `cursor agent plugin list` during build verification). This registry sharing is a property of that Grok
  build, not universal Cursor install guidance.

Config-wired hosts (no native local plugin install):

- **OpenCode**: `opencode plugin add` accepts only an npm/Git specifier, not a
  local path. Wire the global config instead: append `<release>/CONDUCT_CORE.md`
  to the top-level `instructions` array, and append the 38 release skill folder
  paths to `skills.paths`. Preserve existing entries.
- **Continue**: wire `config.yaml` (skills/rules block) and materialize real
  skill directories. Continue's loader filters symlinked skill dirs, so use
  physical directories (or copies), not symlinks. Add the conduct core as an
  always-apply rule and the skill folders under the Continue skills directory.

Catalog-only hosts (no emitted tree this edition): Gemini CLI, Grok, Continue,
Cline, Copilot. Gemini/Grok/Copilot install from a portable build of the root
`skills/` plus a manifest as shown above. Cline is not installed (binary absent;
its slot is covered by other hosts).

### OpenAI path note

The ChatGPT-era plugin store is retired. There is no ChatGPT plugin upload path
for this bundle. The OpenAI distribution path is the **Codex plugin
marketplace** (`codex plugin marketplace add` + `codex plugin add`), using the
emitted `trees/oss/codex` tree.

## Requirements per IDE

- A working host CLI binary on PATH for CLI-mediated installs (claude, codex,
  zcode, qodercli, grok, gemini, muse, agy, copilot, mcode). OpenCode and
  Continue are config-wired (no plugin CLI required).
- A valid host account / auth / quota for runtime model turns. Install and
  registration can succeed while runtime is blocked by quota or auth (see
  Troubleshooting).
- Local tool manifests for the shipped MCP launchers. The only shipped
  `.mcp.json` files are in claude/codex/cursor `winthos-qa`; they launch
  `winthos-computer-use` (local Swift accessibility) and `playwright` from
  locally installed tools. No paid or account-gated MCP server ships.
- mcode requires a physical (non-symlink) plugin root.
- Continue requires materialized (non-symlink) skill directories.

## Privacy

- **No telemetry.** The bundle collects nothing and reports nothing outward.
- **No network calls by the bundle itself.** The bundle is text, skills, routers,
  and local launchers. It does not phone home, fetch remote code, or contact a
  Winthos server. Any network access is performed by the host IDE or by a tool
  the user explicitly runs, under the host's own controls.
- **Local-only execution.** Routers search a bundled local index; tool search is
  session-pinned (auto | local | off) and never auto-invokes a paid backend.
- The distributed edition is scrubbed of owner paths, owner identifiers,
  memory-store names, workspace/session identifiers, example JWTs, and
  credentials. Internal-only artifacts that reference the owner's live policy
  and memory are excluded from the distributed allowlist.
- The conduct core's privacy gates bind every routed capability: private memory
  is never disclosed to unauthorized external services, and data is minimized
  and sanitized before any external dispatch.

## Conduct core summary

`CONDUCT_CORE.md` sets obligations, not mechanics. The host model's native
harness governs tool-call syntax, reasoning, session plumbing, and its own
mandatory safety rules; platform mandatory rules and truthfulness outrank the
core. Highlights:

- **Hard floor**: no fabricated tool calls/paths/results; complete code or exact
  diffs; change only what the task requires; zero em/en/horizontal-bar dashes in
  authored output.
- **Authorization**: capability is never permission. Spending, publication,
  disclosure to new recipients, destructive operations, and production/shared
  state changes require approval. Paid-gated capabilities are never auto-invoked.
- **Security**: offensive and live-action capabilities stay fail-closed without
  an explicit per-run target and authorization (see `SECURITY.md`).
- **Privacy**: private memory supplies facts, never permissions; never disclose
  it to unauthorized services; minimize and sanitize before dispatch.
- **Audit remediation**: every authorized audit includes exact proposed fixes;
  audit-only requests stay read-only; checks are labeled PASSED/FAILED/NOT_RUN.
- **Decisions and debate**: recommend one approach; consequential changes go
  through a two-stage (regular then cold blind) review on locked bytes. Review
  consensus is not deployment approval.

Hosts with a global instruction slot receive the core through that slot; hosts
without one receive it as the on-demand skill `winthos-conduct-core`.

## Troubleshooting

- **Conduct core seems absent**: in most hosts the core is an on-demand skill,
  not always-apply. A first no-tools probe may report it not in context. Load
  the `winthos-conduct-core` skill (read-only) and re-probe; it then quotes the
  hard floor. OpenCode injects the core via `instructions` (always in context).
- **Load proof (`orig-` naming)**: the `orig-*` skill names exist only in this
  bundle. A successful load probe names `orig-*` skills (and may quote the
  conduct core). Quoting the hard floor alone is not bundle-specific proof,
  because that text can also arrive via a host policy; the `orig-*` names plus a
  skill-load probe are the discriminator.
- **Quota/auth blockers (runtime NOT_RUN)**: install/registration can succeed
  while a runtime turn is blocked. Observed examples: Codex blocked by a ChatGPT
  usage limit (quota reset); Gemini CLI `IneligibleTierError` (individuals tier
  discontinued; migrate to Antigravity; enterprise account service-restricted);
  Muse provider 503 / access-denied (resolved via enterprise/API-key auth, LOADED);
  ZCode missing app provider bundle (resolved via an env provider override from
  existing credentials). These are host account/quota issues, not bundle
  defects. Registration and skill-load evidence are recorded separately from
  runtime load.
- **mcode PLUGIN_ROOT_SYMLINK**: the CLI rejects a symlinked plugin root. Use a
  physical `~/.mcode-data/plugins/` directory (preserve any prior symlink as a
  backup).
- **Continue skills not loading**: the loader filters symlinked skill dirs.
  Materialize real directories.
- **Marketplace install fails for a local dir**: claude/codex/zcode install from
  a marketplace. Register the host tree as a local marketplace first
  (`... marketplace add <path>`), then install `<name>@winthos-oss`.

## Support

Contact: winthosai@gmail.com.

## Status

Published with owner authorization on 2026-12-14 as the public GitHub repository
`winsvpn/winthos-harness` (version 0.2.120, build `26a71927a17c1d06`). The
marketplace manifests `claude-plugins/.claude-plugin/marketplace.json` and
`codex-plugins/.agents/plugins/marketplace.json` register the Claude Code and
Codex subfolders. The full 9-host bundle, root `skills/`, and
`gemini-extension.json` ship in the release asset
`winthos-harness-0.2.120-full.zip` (GitHub release `v0.2.120`). See
`PUBLIC_RELEASE_NOTES.md` for the sanitized release summary.