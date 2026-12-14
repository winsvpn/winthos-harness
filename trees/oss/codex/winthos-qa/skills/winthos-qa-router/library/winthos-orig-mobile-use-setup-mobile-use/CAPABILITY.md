---
name: orig-mobile-use-setup-mobile-use
description: Probe and prepare free local mobile tooling so device verification can run, with approval before any install. Use when the user asks to set up mobile tooling, a device is not detected, or an SDK is reported missing.
---

# Mobile tooling setup

**Purpose.** Find what is missing, prove it with probe output, and install only with approval.

## When to use

- No device or simulator is detected.
- The user asks to set up mobile tooling or fix a missing SDK.
- Do not install anything without explicit approval for that step.

## Inputs

- The target platform: Android, iOS simulator, or both.
- The current machine state, read from probes.

## Method

1. Probe what exists: `command -v adb`, `command -v xcrun`, `xcrun simctl list devices`.
2. For Android, check platform-tools, attached devices, and defined virtual devices.
3. For iOS, check command line tools and whether a simulator is booted.
4. Report present and missing pieces with the exact probe output beside each claim.
5. Propose the smallest missing install step. Name the component and the free source.
6. Wait for approval. Then run only the approved step.
7. Re-probe after the approved step and record the new state.

## Checks

- Every claim is backed by a probe command and its output.
- No install ran without explicit approval for that step.
- No account, license purchase, or paid service is required by the method.
- Versions are recorded for each present component.
- A device or simulator is listed by id, not described vaguely.

## Output

- `docs/mobile/setup.md` with a presence table, probe commands, and the approved next step.
- Table columns: component, probe command, result, version, action needed.

## Failure and refusal

- A required component is missing and the user declines installation: stop with a gate message listing what cannot run.
- Never substitute a paid cloud device or an account-gated service for local tooling.
