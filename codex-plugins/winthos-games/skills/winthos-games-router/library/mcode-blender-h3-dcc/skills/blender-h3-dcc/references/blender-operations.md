# Blender operations

Read this reference only when installing or updating the extension, exporting from Blender again,
or building a blockout in the background at the user's request.

## Installation prerequisite

Run the bundled installer before any Blender-side operation:

```bash
python3 "<skill-directory>/scripts/install_extension.py"
```

The output must contain both `Installed` and `Verified`. If Blender is running, ask the user to quit
it completely and restart after installation. Do not claim the new extension is active before that
restart, and do not bypass the extension with raw `bpy` calls.

The bundled extension is version 1.0.7. A new export must use manifest schema v3 and include
`structure_evidence`. Schema v1 or v2 means Blender is still running an old extension; reinstall it,
quit Blender completely, and restart.

The installer selects the highest SemVer archive under `extension/minimax_h3-<version>.zip`. If it
cannot detect Blender automatically, pass `--blender <executable-path>`. To use a user-provided
extension package, pass `--archive <path>`. Stop Blender operations and report a stable error summary
when verification fails.

After restarting, press N in the 3D View and open the **MiniMax Code** tab. If the clipboard still
contains the legacy fallback, the old module remains in memory; reinstall and restart again.

From 1.0.7 onward, the clipboard contains only the user-facing **Blender White-Model Rendering**
trigger and the full path to `preview_video.mp4`. Never write a Skill ID, plugin installation path,
local `SKILL.md` path, or manifest path to the clipboard. Once the Marketplace runtime loads the
Skill, it reads the neighboring `manifest.json` as the structural preflight sidecar. The fallback
inbox does not create `instruction.txt` or `intent.txt`.

## First-time introduction

Explain the two workflows briefly:

- Inside Blender: **MiniMax Code** sidebar → choose a camera → render → open MiniMax Code to generate.
- Conversational: the user describes the subject, action, camera movement, and duration; M3 builds a
  basic white model in the background.

Do not ask a long questionnaire about materials, color temperature, or background settings. Ask
only whether the user wants one-click rendering or a one-sentence custom appearance.

## Conversational blockout

1. Confirm subject, action, camera movement, and duration. Default to 24 fps.
2. Use `blender --background --python-expr` to create primitives, animation keyframes, and camera
   animation.
3. Reuse the installed extension with
   `from bl_ext.user_default.minimax_h3.services import preview_exporter`, then call
   `export_preview(..., export_mode="white_model")`.
4. Write outputs to a temporary directory and ask the user to approve the white model before
   entering the main Skill workflow.

Do not open or overwrite an existing `.blend` file unless the user explicitly requests it. If the
asset is too complex for primitives, recommend that the user build it in Blender and send it from
the extension.
