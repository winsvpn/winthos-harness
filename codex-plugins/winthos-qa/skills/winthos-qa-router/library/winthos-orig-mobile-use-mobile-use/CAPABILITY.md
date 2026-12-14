---
name: orig-mobile-use-mobile-use
description: Operate a locally attached Android device or iOS simulator for authorized app verification using free local tooling. Use when the user asks to drive a phone, tap through an app, or verify mobile behavior on a local device.
---

# Local device operation

**Purpose.** Verify app behavior on a local device with free tooling and verified actions.

## When to use

- The user names a local device and authorizes specific actions on it.
- A mobile flow needs runtime verification.
- Do not use on a device the user did not name. Do not use a paid cloud device farm.

## Inputs

- The exact target: Android serial or iOS simulator identifier.
- The authorized action list and the app identifier.

## Method

1. Confirm the user named the device and authorized these actions.
2. Probe for free local tooling: `adb` for Android, `xcrun simctl` for iOS simulators.
3. List targets with `adb devices -l` or `xcrun simctl list devices booted`. Pick the exact id.
4. Capture the current state before acting, using a local screenshot into the workspace.
5. Act with the narrowest command, for example `adb -s <serial> shell input tap <x> <y>`.
6. Re-read state after each action. A command returning zero is not proof the UI changed.
7. Stop at any login, payment, permission grant, or CAPTCHA and hand back to the user.

## Checks

- The target id is recorded and matches the device the user named.
- Every action is verified by a fresh state read.
- No credential is entered and no purchase is made.
- Screenshots and logs stay in the workspace. Nothing is uploaded.
- Tool presence was probed, not assumed.

## Output

- A device run log with target, commands, exit statuses, and verified outcomes.
- Screenshots saved under a workspace artifacts folder, referenced by relative path.

## Failure and refusal

- Tool absent or no device attached: stop and report a gate message naming the missing tool or target.
- Do not install silently. Do not substitute a paid or account-gated device service.
