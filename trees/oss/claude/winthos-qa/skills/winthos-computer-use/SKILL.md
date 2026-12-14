---
name: winthos-computer-use
description: "Automate macOS desktop apps and web UIs with Accessibility-first zero-screenshot Computer Use via native IDE CUA or the clean-room winthos-computer-use MCP server (winthos-computer-use-mcp: list_apps, get_app_state AX diffs, element_index actions) and Playwright browser_snapshot. Use when the user asks for computer use, desktop control, or GUI automation."
---

# Winthos Accessibility-First Computer Use

Drive desktop applications and web interfaces using compact Accessibility trees and incremental
diffs rather than screenshot loops.

## Zero-Screenshot Principle

1. Prefer semantic Accessibility trees (macOS AXUIElement) and structured element indices over
   pixel capture.
2. Never save screenshots to disk during normal automation, and never run repetitive full-screen
   capture loops that burn vision tokens.
3. Request a raster image only when an application renders an opaque custom canvas with no usable
   Accessibility nodes, and explain why before doing so.

## Host-Native Priority and Registration Matrix

1. **Codex**: use the native Accessibility Computer Use integration (`get_app_state` incremental
   AX diffs and `element_index` targeting). `install.py` emits a CLI-mediated `winthos-qa` release
   containing `.mcp.json` and `bin/winthos-computer-use-mcp-launch`.
2. **Cursor**: use the native `Cursor Computer Use.app` (`CUCursorService`) sidecar when available,
   backed by the clean-room `winthos-computer-use` MCP server (`winthos-computer-use-mcp`).
   `install.py plan --host cursor --include winthos-qa --allow-ungated-cursor-mcp` followed by
   `install.py install --host cursor --include winthos-qa --allow-ungated-cursor-mcp --plan-sha <sha>`
   merges `mcpServers.winthos-computer-use` and `mcpServers.playwright` into
   `~/.cursor/mcp.json` using the manifest-verified `<release>/bin/winthos-computer-use-mcp-launch`
   wrapper while preserving foreign MCP servers and clean rollback.
3. **ZCode**: `install.py --host zcode` is `NOT_COVERED`; use the built-in `zcode-cua-plugin`
   Accessibility-first `get_app_state` mode without screenshot capture. Sensitive MCP servers are
   not registered by `install.py` and must not be configured manually unless the host has a
   verified enforceable approval gate.
4. **Claude Code**: CLI-mediated install (`install.py` stages immutable releases with `.mcp.json`
   and `bin/winthos-computer-use-mcp-launch`; native plugin CLI registers the server).
   **Qoder, Muse, Antigravity**: no sensitive plugin MCP declaration or launcher is emitted while
   the host lacks a wired Winthos PreToolUse hook; sensitive MCP servers must not be configured
   manually unless the host has a verified enforceable approval gate.
5. **MiniMax (`mcode`)**: `install.py` copies skill trees into `~/.minimax/plugins/winthos-qa`
   without sensitive plugin MCP declarations while `mcode` has no wired PreToolUse hook;
   sensitive MCP servers must not be configured manually unless the host has a
   verified enforceable approval gate.
6. **OpenCode**: skills-only delivery (`install.py` emits no sensitive plugin MCP declaration
   while OpenCode lacks a wired Winthos PreToolUse hook; sensitive MCP servers must not be
   configured manually unless OpenCode has a verified enforceable approval gate).
7. **Copilot, Cline, Continue, Devin, Grok (`status_only` hosts)**: outside `install.py`; inspect
   readiness via `winthos_harness.py ide-status` only. Sensitive MCP servers are withheld and
   must not be configured manually unless the host has a verified enforceable approval gate.

**Manual MCP Registration Policy**: `winthos-computer-use` / `winthos-computer-use-mcp` must not
be configured manually in a host's native MCP configuration unless that host has a
verified enforceable approval gate.

## Universal MCP Workflow (`winthos-computer-use`)

1. Resolve the clean-room native macOS `arm64` Swift `ApplicationServices` (`AXUIElement` +
   `NSWorkspace` + `CGEvent`) executable via `~/.agents/winthos/tools/winthos-computer-use-mcp.json`
   (or `<release>/bin/winthos-computer-use-mcp-launch winthos-computer-use`, never implicit PATH).
2. Call `list_apps` to identify running applications and target bundle or process identity.
3. Call `get_app_state` for the target app to inspect compact AX text and incremental tree diffs
   without stealing window focus.
4. Act strictly through semantic `element_index` calls: `click`, `perform_secondary_action`,
   `set_value`, `select_text`, `scroll`, `drag`, `press_key`, and `type_text`.
5. Re-read only the incremental AX diff after state-changing actions to verify the transition.

## Web Automation (`playwright`)

For web pages, use `playwright` MCP `browser_snapshot` (accessibility tree snapshot) and semantic
ref targeting instead of `browser_take_screenshot`.

## Authorization and Safety

- Require explicit user intent before controlling desktop applications.
- Pause and ask for explicit confirmation before destructive UI actions, credential or security
  prompts, financial transactions, or external submissions.
- Never inspect credential stores, `.env` files, or private memory files via GUI automation.
- Report exact tools invoked, target application or page, and observed AX state transitions.
