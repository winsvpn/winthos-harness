# Install matrix (0.2.120 candidate)

Registration is CLI-mediated where the host requires it. No installer binary or per-IDE install
manifest ships in the distributed tarball: `install/` contains only this matrix. The build-workspace
engine `install.py` (not distributed) copies accepted trees to an immutable release directory and
journals a pending native command; it never edits host config silently and never claims a CLI
registration it did not observe. Rollback preserves pending native registrations explicitly.

Public delivery surfaces: the GitHub repository `main` carries only the Claude
Code and Codex marketplaces (`claude-plugins/`, `codex-plugins/`) plus shared
metadata, to satisfy the Claude directory archive-size limit. The other seven
host trees, root `skills/`, and portable manifests ship in the full-bundle
release asset `winthos-harness-0.2.120-full.zip` (GitHub release `v0.2.120`).
`Emitted tree` below refers to the full bundle; `<release>` in install commands
is the extracted release-asset directory.

`Emitted tree` records whether this edition actually ships a `trees/oss/<host>/` directory. Nine
hosts are emitted (yes); five listed IDEs have no emitted tree (no) and are catalog/status-only.

| IDE | Emitted tree | Mechanism | Verified native command (help probed 2026-12-13) |
|---|---|---|---|
| Qoder | yes | plugin install from immutable release | NOT_RUN: qoder CLI plugin form not probed |
| Claude Code | yes | plugin install (marketplace required) | claude plugin install <plugin> (use plugin@marketplace; installs from available marketplaces) |
| Antigravity | yes | CLI-mediated, journaled pending_cli | agy plugin install <target> (supports plugin[@marketplace]) |
| Cursor | yes | plugin dir + mcp.json merge (owner-run) | NOT_RUN: cursor CLI plugin form not probed |
| Codex | yes | marketplace add then plugin add | codex plugin marketplace add <path>; codex plugin add <name> (local dir needs a marketplace entry first) |
| OpenCode | yes | plugin add to global config (npm/Git specifier only) | opencode plugin add <package> (package is an npm registry or Git package specifier, not a local path) |
| Gemini CLI | no | extensions install from local path | gemini extensions install <source> (git URL or local path); no emitted tree this edition |
| ZCode | yes | plugins install (marketplace required) | zcode plugins install <plugin>[@marketplace] (installs from a known marketplace) |
| Grok | no | plugin install from local path | grok plugin install <SOURCE> (git URL, GitHub shorthand, or local path); no emitted tree this edition |
| Muse | yes | plugins subcommand exists | muse plugins <command>; install form NOT_RUN |
| MiniMax/mcode | yes | plugin dir (winthos-core-1..5 plus domain packages) | NOT_RUN |
| Continue | no | config.yaml skills block | NOT_RUN; no emitted tree this edition |
| Cline | no | rules dir + MCP settings | NOT_RUN; no emitted tree this edition |
| Copilot | no | copilot-instructions.md + MCP | NOT_RUN; no emitted tree this edition |

Notes:
- The seven verified native command forms above were help probed on 2026-12-13 and are recorded in
  receipts/cli-help-probes.json (build-workspace-only, not shipped): claude plugin install, agy plugin
  install, gemini extensions install, opencode plugin add, grok plugin install, codex plugin
  marketplace add plus plugin add, zcode plugins install. Any unsupported or unprobed form is recorded
  NOT_RUN rather than faked; the muse plugins install form is NOT_RUN.
- CLI argument caveats observed in receipts/cli-help-probes.json (build-workspace-only): `opencode
  plugin add` takes an npm registry or Git package specifier (not a local directory path); `claude
  plugin install` and `zcode plugins install` install from a marketplace (a local dir must first be
  registered as a marketplace, e.g. via `codex plugin marketplace add` for codex).
- mcode ships its core capabilities partitioned across winthos-core-1, winthos-core-2, winthos-core-3,
  winthos-core-4, and winthos-core-5 (package-limit packing), plus the other domain packages.
- MCP servers shipped: only the winthos-qa .mcp.json launchers in claude, codex, and cursor, which
  launch winthos-computer-use (local Swift AX) and playwright from locally installed tool manifests
  under ~/.agents/winthos/tools/. No winthos-kb or winthos-harness MCP server ships. No paid or
  account-gated server is shipped.
- Conduct core delivery: hosts that read a global instruction file receive CONDUCT_CORE.md content
  through their native policy slot; hosts without one receive it as the bundled skill
  skills/winthos-conduct-core/SKILL.md (also emitted under trees/oss/*/winthos-core*/skills/).
- Internal edition additionally resolves INTERNAL_REFERENCES.md; distributed edition omits it.
- All receipts/ references in this document are build-workspace-only artifacts and are excluded from
  the distributed tarball.