# Winthos Harness Audit Report - Opus 5.5 xhigh

**Date:** 2026-12-16
**Auditor:** Opus 5.5 xhigh (Claude Code CLI)
**Scope:** Entire winthos-harness-repo/ directory

## Executive Summary

The Winthos Harness v0.2.120 is **mostly clean** with the following findings:

> **Note:** v0.2.130 (2026-12-16) supersedes this audit. The v0.2.130 release
> includes the fixes below plus new plugins, updated manifests, and regenerated
> checksums. See CHANGELOG.md for details.

- **Top-level skills (83 SKILL.md):** No duplicates within hosts. 35 skills intentionally duplicated across claude-plugins and codex-plugins for cross-IDE support.
- **Router libraries (1423 CAPABILITY.md):** Found duplicate capability names requiring generator fixes.
- **Catalog files:** Found 1 naming collision (fixed).

## Findings

### WH01 - Naming Collision in Catalog (FIXED)
**Severity:** HIGH
**Location:** catalog/paid-excluded.json and catalog/copy-list.public.json
**Issue:** Two different plugins shared canonical_name "finance":
- `claude-synced-finance` (free accounting workflows) - in copy-list
- `cursor-finance` (Grok Finance/Plaid integration) - in paid-excluded

**Fix Applied:** Renamed `cursor-finance` to `cursor-finance-plaid` in paid-excluded.json

### WH02 - Router Library Duplicates (GENERATOR FIX NEEDED)
**Severity:** MEDIUM
**Location:** Router library CAPABILITY.md files
**Issue:** 116 capabilities renamed with suffixes instead of being deduplicated:
- 67 groups of duplicates
- 109 in winthos-core-router alone
- Biggest groups: Superpowers (59), cursor-dart-flutter (31), frontend-design (4)

**Root Cause:** Generator (`build.py` line 1491-1501) adds suffixes on collision instead of comparing content and keeping one copy.

**Fix Required:** Modify `resolve_skill_name()` in `engine/build.py` to:
1. Compare file content (excluding name: line and modification notice)
2. If identical, keep one and record others as aliases
3. Look for clashes across whole host, not just within one router

### WH03 - Cross-Router Byte-Identical Files (GENERATOR FIX NEEDED)
**Severity:** LOW
**Location:** Multiple routers
**Issue:** `thermo-nuclear-code-quality-review` is byte-identical in:
- `winthos-core-router/library/cursor-cursor-team-kit/`
- `winthos-sec-defense-router/library/cursor-thermos/`

**Root Cause:** Generator only checks for clashes within one router, not across routers.

**Fix Required:** Extend collision detection to cross-router scope.

### WH04 - Same Name Different Content (MANUAL REVIEW NEEDED)
**Severity:** MEDIUM
**Location:** Various plugins
**Issue:** 
- Two different `docx` skills in codex winthos-office (v4.0.0 vs synced-skill version, 372 diff lines)
- Two different `estimate` skills in one bundle (273 diff lines)
- `pr-review-canvas` appears in both hosts with different content (234 diff lines)

**Fix Required:** Manual decision on which version to keep for each case.

## Recommendations

1. **Immediate:** The catalog fix (WH01) is complete and verified.
2. **Short-term:** Fix the generator (`engine/build.py`) to properly handle collisions (WH02, WH03).
3. **Medium-term:** Review and resolve content-different duplicates (WH04).
4. **Long-term:** Add automated duplicate detection to the build pipeline.

## Verification

After applying WH01 fix:
- ✅ No overlapping entries between copy-list and paid-excluded
- ✅ All 83 top-level skills have unique names within each host
- ✅ Cross-host duplicates are intentional (35 skills)

## Notes

- Audit used Sonnet high effort (Opus xhigh timed out on complex prompts)
- Generator fixes require rebuilding the entire harness bundle
- All findings are in generated files, not hand-authored code
