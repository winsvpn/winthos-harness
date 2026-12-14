# Public release notes: Winthos Harness 0.2.120

Release date: 2026-12-14. Build id: `26a71927a17c1d06`. Version: 0.2.120.
Repository: https://github.com/winsvpn/winthos-harness (public).
Support contact: winthosai@gmail.com.

## What was published

The locked build's distributed allowlist is published in two faces:

- **Repository `main`** (marketplace surface): root marketplace manifests
  `.claude-plugin/marketplace.json` (Claude Code) and
  `.agents/plugins/marketplace.json` (Codex), both named `winthos-oss`, with
  plugin sources `./claude-plugins/<name>` and `./codex-plugins/<name>`. The
  self-contained plugin dirs live in `claude-plugins/` and `codex-plugins/`
  (each also carries its own subfolder marketplace manifest). Shared metadata:
  `CONDUCT_CORE.md`, `README.md`, `PRODUCTION_README.md`, `SECURITY.md`,
  `CHANGELOG.md`, `PUBLIC_RELEASE_NOTES.md`, `LICENSE`, `install/INSTALL_MATRIX.md`,
  the three public catalog files (`registry.public.json`, `copy-list.public.json`,
  `paid-excluded.json`), `THIRD_PARTY_NOTICES.md`, `licenses/` (149 third-party
  capability license directories), and `checksums/checksums.sha256`.
- **Release asset** `winthos-harness-0.2.120-full.zip` (GitHub release `v0.2.120`):
  the complete allowlist, adding root `skills/` (38 skill directories),
  `trees/oss/` (9 emitted host trees, each plugin dir carrying its host manifest),
  `commands/`, `.qoder-plugin/`, and `gemini-extension.json` (name
  `winthos-harness`, version 0.2.120, root `skills/` as its skills directory).

The repository keeps the two marketplace subfolders plus the root marketplace
manifests so the Claude directory archive-size validation passes; the full
bundle is preserved byte-for-byte in the release asset and in git history.
Internal-only artifacts (receipts, originals, vendored sources, internal
catalogs, build scripts) are not published.

## Install

    claude plugin marketplace add winsvpn/winthos-harness
    claude plugin install winthos-core@winthos-oss --scope user

    codex plugin marketplace add winsvpn/winthos-harness
    codex plugin add winthos-core@winthos-oss

Any plugin listed in the root marketplace manifests installs the same way.
Local per-IDE install forms are documented in `PRODUCTION_README.md` and
`install/INSTALL_MATRIX.md`.

## Audit lineage (read-only, two-stage debate)

The locked build passed a two-stage review: unanimous regular agreement, then
unanimous cold blind APPROVE on the final locked bytes.

- Regular rounds 1-10: findings closed round by round; round 7 reached zero of
  any class with a clean-rebuild proof; rounds 9 and 10 closed the blind
  findings at zero of any class.
- Cold blind rounds 1-3 (no history, lineage, or peer verdicts): round 3
  APPROVE with zero blocking, zero nonblocking, zero preference.
- A bounded delta blind review of the ZCode marketplace manifest addendum
  returned APPROVE with zero findings.
- Production blind rounds 1-4 (docs and metadata delta): round 4 APPROVE with
  zero findings of any class. Final state: zero of any class.

Requirement verdicts at lock: free-only PASS, license integrity PASS, privacy
PASS, conduct and style PASS, router safety PASS, provenance PASS, install
matrix honesty PASS.

## Install and load verification: 11 LOADED / 2 NOT_RUN

Verified on the build machine before publication (local install and load
probes; the load-proof discriminator is the bundle-only `orig-*` skill names).

LOADED (11): Claude Code, Qoder, OpenCode, Copilot, Antigravity, Grok, Cursor
(via the shared Grok registry on the verification machine), MiniMax Code
(mcode), ZCode, Continue, Muse (enterprise/API-key auth).

NOT_RUN (2), with causes:

- Codex: all 8 plugins installed and enabled; the runtime turn was blocked by
  a ChatGPT usage limit (quota resets 2026-12-19; re-verification scheduled).
  Registration succeeded; this is a host account quota issue, not a bundle
  defect.
- Gemini CLI: extension installed; OAuth fixed, but the account hits
  `IneligibleTierError` (individuals tier discontinued; migrate to
  Antigravity, which is LOADED and covers the Google slot). The enterprise
  account is additionally Google-service-restricted (appeal required).

Runtime behavioral compliance of a host model with the conduct core is a
separate trial and is NOT_RUN.

## Free-only policy

- Only free, local, license-clean capabilities ship. 71 paid/account-gated
  capabilities are excluded (`catalog/paid-excluded.json`) and ship nothing.
- The metered OpenAI image-generation script was removed from
  `copilot-app-impeccable`; paid cloud pointers were removed from
  `qoder-agent-browser`.
- Paid-gated capabilities are never auto-invoked. Tool search is session-pinned
  (auto | local | off) and never calls a paid or account-gated backend.
- No telemetry and no network calls by the bundle itself; execution is local.

## License structure

- Winthos-original content (conduct core, routers, original skills, authored
  docs) is MIT. See `LICENSE`.
- Third-party components keep their upstream licenses: 149 per-capability
  license directories under `licenses/`, cataloged in `THIRD_PARTY_NOTICES.md`
  (capability, SPDX identifier, version, vendor).
- Every content-modified Apache-2.0 file carries an in-file modification
  notice as required by Apache-2.0 section 4(b); upstream LICENSE and NOTICE
  files are preserved.

## Integrity and privacy

- `checksums/checksums.sha256` covers every repository file (except the checksums
  directory); verified with `shasum -a 256 -c` (exit 0). The full-bundle release
  asset carries the same allowlist bytes.
- The published allowlist was scanned for owner-private identifiers (owner
  paths, owner name, workspace identifiers, session identifiers) with zero
  hits. No credentials, no session UUIDs, and no owner-private paths ship.
- The only contact address published is the public support contact
  winthosai@gmail.com.

## Public packaging limits

Claude directory validation rejects files over 5 MiB, plugin folders over 10,000
files, repositories over 100,000 files, and archives over 50 MiB compressed /
256 MiB uncompressed / 200 MiB inside the plugin folder. Remedies applied:

- The public catalog is slim (per-capability metadata, skills, licenses; full
  payload file lists remain in the internal build), under 5 MiB per file.
- Checksums ship as a single `checksums/checksums.sha256` (1.8 MiB) covering the
  repository allowlist.
- Each marketplace lives in its own subfolder (`claude-plugins/` 2,655 files,
  `codex-plugins/` 6,476 files), under the 10,000-file plugin-folder limit.
- The 7 non-marketplace host trees and root `skills/` moved out of the repository
  into the full-bundle release asset, bringing the repository to 9,471 files and
  about 127 MiB uncompressed, under the archive-download limit. No capability is
  dropped; the release asset preserves the full 9-host bundle.
