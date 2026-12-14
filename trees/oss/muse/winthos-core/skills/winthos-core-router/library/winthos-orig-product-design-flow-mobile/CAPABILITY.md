---
name: orig-product-design-flow-mobile
description: Specify mobile flows with navigation patterns, permission paths, thumb reach, and interruption handling. Use when the user asks for mobile app flows, phone navigation, or permission and offline behavior.
---

# Mobile flows

**Purpose.** Specify a mobile flow that survives small screens, permissions, and interruptions.

## When to use

- A feature runs on a phone, foldable, or tablet.
- The user asks for app navigation or a mobile flow.
- Do not use for responsive web layout review. Use the responsive skill.

## Inputs

- Target platform, minimum OS version, and device classes.
- The stories and the permissions the feature needs.

## Method

1. Fix platform and minimum version. Note what the minimum version cannot do.
2. List screens and pick the navigation pattern: stack, tabs, or modal.
3. Map thumb-reach zones. Put primary actions in the lower two thirds.
4. Add each permission prompt with a plain pre-prompt and a denied path.
5. Handle interruption, background return, offline, and slow network.
6. Specify gestures, haptics, and what happens when a gesture conflicts with system navigation.
7. Write the Mermaid flow and the screen table, then check tap target sizes.

## Checks

- Primary actions are reachable in the lower two thirds of the screen.
- Every permission has a denied path that still leaves the app usable.
- Offline and resume behavior are stated for each screen that needs data.
- Tap targets are at least 44 by 44 points.
- Foldable and tablet behavior is stated or explicitly out of scope.

## Output

- `docs/design/flow-mobile.md` with a Mermaid block and a screen table.
- Table columns: screen, navigation, permissions, states, reach zone, target size.

## Failure and refusal

- Device class unknown: ask which classes are in scope. Do not assume a phone-only layout.
- A permission is essential and has no denied path: report it as a blocking design defect.
