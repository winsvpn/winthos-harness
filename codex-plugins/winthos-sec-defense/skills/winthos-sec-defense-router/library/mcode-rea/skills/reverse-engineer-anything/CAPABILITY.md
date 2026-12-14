---
name: reverse-engineer-anything
description: Reverse engineer native binaries, .NET assemblies, JavaScript/Electron apps, packages, Android, firmware and explicitly requested runtime behavior with REA. Trace features, compare versions, decompile and reconstruct with evidence. Do not use for ordinary analysis of a complete source repository.
---

# REA Reverse Engineering

Adapted for MiniMax Code by Inside from morluto/rea, under the MIT license retained at the plugin root. The MCP runtime is pinned to rea-agents@6.4.0.

## MiniMax Code integration

This plugin already declares the rea stdio MCP server. Do not run `rea setup`, `rea mcp add`, or change global MCP, other agents, approvals or host configuration to register it again. Installing this plugin does not install native analysis engines. Requires Node.js 22.x >=22.19, 24.x >=24.11, or >=26 and npm; first launch downloads the pinned release. Native decompilation needs an existing Hopper, Ghidra or IDA installation. Android and other providers have additional platform/tool requirements; do not promise universal availability.

Read the [complete upstream workflow](UPSTREAM.md), then only the relevant reference. UPSTREAM.md and references retain the original evidence contracts; their cross-client setup guidance is reference material, subordinate to this MiniMax Code integration contract. Answer in the user's language; preserve API identifiers.

When tools are available, use their actual names and schemas without repeating doctor. If absent, inspect plugin enablement and host diagnostics. When terminal use is in scope, `npx -y rea-agents@6.4.0 mcp doctor --json` checks startup, catalog and version. Report blockers precisely; do not switch to latest or rewrite host configuration as a workaround.

## Investigation

1. Establish the exact user-selected target and question. Do not select an unrelated artifact from old reports or nearby fixtures. Use ordinary repository tools for source-only questions.
2. Route ASAR/extracted JS/Electron to `analyze_javascript_application`, .NET to `inspect_managed_artifact`, APK to `inspect_android_package`, and native binaries to `open_binary` followed by focused functions/references. For iOS IPAs, inventory with `open_binary` and `inspect_artifact`, then pass the evidence to `project_apple_application_graph` for extensions, frameworks and executable candidates; verify declarations with `inspect_plist`. Extract and inspect available Mach-O files when needed. Package inventory is not complete decompilation; do not promise recovery of encrypted code. Android method decompilation requires a separately configured JADX MCP JAR and Java 17+. Follow the upstream route table for other formats, constrained by current schemas and session availability.
3. For large JS applications request `detail: "summary"`, retain `parent_evidence_id`, page with `inspect_analysis_view`, then trace returned node identities. Do not repeat an identical producer to recover truncated output.
4. Start statically. Launching/attaching targets, browser scenarios, device operations and extraction must remain within the requested scope and host permissions. Do not expand to unrelated applications, credentials or data. Follow host Browser rules for its in-app browser; REA must not bypass them.
5. Cite Evidence IDs, locations and digests. Separate observation, inference and unknowns; static evidence is not execution evidence. Implement requested reconstructions with ordinary coding tools and tests without claiming complete original-source recovery.
6. Report answered/unanswered questions, prerequisites and coverage limits. Close native sessions opened for this investigation when finished.

## Focused references

- [JavaScript/Electron and comparisons](references/javascript-applications.md)
- [Native, managed and artifacts](references/native-and-artifacts.md)
- [Android](references/android-applications.md)
- [Runtime observation](references/runtime-observation.md)
- [Evidence and verification](references/evidence-workflows.md)
- [Connection and provider recovery](references/connection-and-recovery.md)
