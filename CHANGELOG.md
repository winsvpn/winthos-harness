# Changelog

All notable changes to the Winthos Harness bundle are documented here. The
format follows Keep a Changelog; versions follow the bundle version scheme.

## [0.2.130] - 2026-12-16

Build `4e3f4e3a`. Release metadata, manifest, and documentation update.

### Fixed

- While-else bug fix in `build.py`: corrected control flow in the build pipeline
  that could cause incorrect behavior when the while loop completed without a
  break.

### Added

- New plugins: `winthos-ai-redteam`, `winthos-qa`, `winthos-sec-offense`,
  `winthos-seo`, `winthos-trading`. These extend the marketplace surface with
  AI red teaming, QA automation, offensive security, SEO, and trading
  capabilities.

### Changed

- Updated all documentation references from 0.2.120 to 0.2.130.
- Regenerated checksums over the full repository allowlist.
- Updated marketplace manifests (`.claude-plugin/marketplace.json` and
  `.agents/plugins/marketplace.json`) to include new plugins.
- Updated catalog files (`registry.public.json`, `paid-excluded.json`) to
  reference v0.2.130.

---

## [0.2.120] - 2026-12-14

Final build `26a71927a17c1d06`. Release-ready candidate, published with owner
authorization on 2026-12-14 (see Public release below). Review consensus is not
deployment approval; publication required separate owner authorization.

### Public release (2026-12-14)

- Published to the public GitHub repository `winsvpn/winthos-harness` with
  owner authorization. No other external publication.
- Marketplace surface: root manifests `.claude-plugin/marketplace.json`
  (Claude Code, 7 plugins) and `.agents/plugins/marketplace.json` (Codex,
  8 plugins), name `winthos-oss`, with sources `./claude-plugins/<name>` and
  `./codex-plugins/<name>` into self-contained per-host subfolders. The
  subfolders also carry their own marketplace manifests. Root manifests are
  required for `claude/codex plugin marketplace add winsvpn/winthos-harness`
  (github-root source); verified resolving at the published commit. Per-host
  subfolders keep each plugin folder under the Claude directory 10,000-file
  limit.
- The 7 non-marketplace host trees, root `skills/`, `commands/`, `.qoder-plugin/`,
  `.claude-plugin/`, and `gemini-extension.json` ship in the full-bundle release
  asset `winthos-harness-0.2.120-full.zip` (GitHub release `v0.2.120`), keeping the
  repository under the Claude directory archive-size limit (50 MiB compressed /
  256 MiB uncompressed). No capability is dropped; the asset preserves the full
  9-host bundle byte-for-byte.
- `README.md` leads with the public marketplace install commands and carries the
  production readme content; `PRODUCTION_README.md`, `PUBLIC_RELEASE_NOTES.md`,
  and `install/INSTALL_MATRIX.md` describe the two delivery surfaces.
- Regenerated `checksums/checksums.sha256` (single manifest) over the repository
  allowlist; verified with `shasum -a 256 -c` (exit 0).
- Publication receipt: `receipts/publication.json` (build-workspace-only).

### Build lineage

One registry recompile chain from the locked 0.2.119 baseline through every
intermediate to the final locked bytes:

```
249f2670b8a7ea7b -> 48a5ddd6556e352b -> 5d3db90389daeee6 -> 131d6c01d168607f
-> dd55b97e700f460d -> fa83464b8529e30b -> 26a71927a17c1d06
```

- Baseline locked registry 0.2.119 sha256 prefix `72daede53d4c8b99`.
- `5d3db90389daeee6`: prior shipped 0.2.120 build (pre-fix).
- `131d6c01d168607f` / `dd55b97e700f460d`: round-1 fix intermediate / round-1 final.
- `fa83464b8529e30b`: fix-run intermediate.
- `26a71927a17c1d06`: final locked build. 87 `WINTHOS_BUILD_ID` files all equal
  this id; `trees/oss` holds 46468 files (including the ZCode marketplace
  addendum). Public catalog sha256 prefix `842b092797c3773c`.

### Audit rounds (Neon xhigh, strict_model, read_only)

Two-stage debate: unanimous regular agreement, then unanimous cold blind
APPROVE on the final locked bytes.

- Regular rounds 1-10: R1 (6 blocking + 4 nonblocking: paid sub-skills, metered
  image script, license gaps, gate owner literals, router docs, provenance);
  R2 (3 blocking + 3 nonblocking regressions: gate regex breakout, license
  over-promotion, Apache 4(b) in-file notices); R3-R6 (preference/nonblocking
  polish); R7 (zero of any class, clean-rebuild proof); R8 (blind-1 closed);
  R9 (zero of any class); R10 (blind-2 closed, zero of any class).
- Cold blind rounds 1-3 (no history/lineage/peer verdicts): B1 (4 blocking +
  5 nonblocking: paid Winthos wrappers, metered eval harness, root license
  union, 4(b) on compiler rewrites, residual pointers, triggers, receipts,
  install matrix, nested NOTICE); B2 (2 blocking + 1 nonblocking: nested
  source_plugin_dir/session UUIDs in public catalogs, hardcoded scratch path,
  unanchored PRIVATE regex); B3 (APPROVE; zero blocking, zero nonblocking, zero
  preference).
- Delta blind: NEON_BLIND_DELTA1 (APPROVE, zero findings) reviewed the ZCode
  marketplace manifest addendum (`.zcode-plugin/marketplace.json` +
  `marketplace.json`, 10 plugins) before the release lock was reasserted.

Requirement verdicts at lock (B3): free-only PASS, license integrity PASS,
privacy PASS, conduct + style PASS, router safety PASS, provenance PASS,
install matrix honesty PASS.

### Install and load verification

Local install + load verification only (no publishing, no upload, no remote
marketplace). Final: **11 LOADED / 2 NOT_RUN**.

- LOADED (11): Claude Code, Qoder, OpenCode, Copilot, Antigravity, Grok, Cursor
  (via the shared Grok registry), MiniMax Code (mcode), ZCode, Continue, Muse
  (enterprise/API-key auth; muse-ember-1.1 verbatim hard floor + orig- names).
- NOT_RUN (2), with causes:
  - Codex: 8 plugins enabled; runtime blocked by a ChatGPT usage limit (quota
    reset); scheduled re-verification.
  - Gemini CLI: extension installed; OAuth fixed and shadowing removed, but
    `IneligibleTierError` (individuals tier discontinued; migrate to
    Antigravity, which is LOADED); the enterprise account is additionally
    Google-service-restricted (appeal required).
- Load-proof discriminator: `orig-*` skill names exist only in this bundle; a
  load probe names them (and may quote the conduct core). The conduct core ships
  as an on-demand skill in most hosts. ZCode load was verified via an env
  provider override from existing credentials (no persistent config mutated);
  Continue load required materializing symlinked skill dirs (the loader filters
  symlinks). Verification receipts (`INSTALL_VERIFICATION.md`, `runtime-summary.json`) are
  build-workspace-only and not shipped.

### Paid-leftover removals

- New bundle and every install location: zero `open-seo` / `mcp-gsc` /
  `courtlistener` / paid `mcp-builder`.
- Owner authorized removal of pre-existing paid-gated registrations from older
  installs: `winthos-seo` / `winthos-legal` uninstalled in Claude and Qoder;
  verified not installed in Codex (`codex plugin remove` returned "not
  installed (marketplace listing remains)") (`receipts/removals.json`, with
  before/after backups).
- The Grok/Continue `mcp-builder` symlinks point to the FREE MCP-building
  methodology skill (not the paid `claude-synced-skill-mcp-builder`, which is
  excluded). The earlier paid flag was reversed on evidence; those symlinks were
  left in place.

### Added (production-readiness packaging, 2026-12-14)

- `LICENSE` (MIT for Winthos-original content; third-party stays under its own
  licenses; Apache-2.0 section 4(b) modification notices).
- `PRODUCTION_README.md` (distribution guide, verified per-IDE install forms,
  free-only policy, privacy, conduct summary, troubleshooting).
- `SECURITY.md` (gating model, immutable sensitive-path guards, opt-in owner
  hardening, paid-gated exclusion, vulnerability channel).
- `CHANGELOG.md` (this file).
- `checksums/checksums.sha256` (sha256 of every repository allowlist file).
- `receipts/production-readiness.json` (scan results, manifest consistency,
  publish-preparation checklist; build-workspace-only).

### Fixed / carried from the audit chain

- Free-only: removed metered OpenAI image generation (`copilot-app-impeccable`)
  and paid cloud pointers (`qoder-agent-browser`); excluded 71 paid/account-gated
  capabilities and the paid Winthos wrappers; dropped paid sub-skills.
- License integrity: root license union (149 capabilities), per-skill upstream
  LICENSE, Apache-2.0 section 4(b) in-file notices on every content-modified
  Apache file (149 unique paths; 71 root + 646 host copies), 5 example-JWT
  scrubs, preserved NOTICE files.
- Privacy: scrubbed owner paths/identifiers/memory-store names/session UUIDs/
  JWTs from the distributed allowlist; sanitized nested public-catalog fields;
  excluded internal-only artifacts.
- Router safety: fail-closed gate with immutable generic guards under hostile
  configs; fail-closed launcher; session-pinned tool search (auto | local | off)
  documented across all routers.

### Limits / NOT_RUN

- Runtime load unverified for Codex (quota) and Gemini (tier / service restriction).
  Muse resolved via enterprise/API-key auth (LOADED).
- Model behavioral compliance trial on the bundle: NOT_RUN.
- Publication: owner-authorized public release on 2026-12-14 (see Public
  release above). The packaging phase itself performed no publication or upload.