---
name: code-video
description: Create editable coded animations, titles, charts and explainer videos in MiniMax Video, with speech or H3 tools configured by the user in MiniMax Code.
---

# Create videos with code

Use coded animation for precise typography, diagrams, charts and titles. Use the user's configured H3 or other video tool for realistic footage. Both can share a timeline; do not route coded animation through an image or video generation model.

1. Read the current project using this plugin's tools. Call target_project, then inspect dimensions, frame rate, assets, timeline and existing drafts. Ask which project when ambiguous.
2. Load create-motion-graphics with load_skill and inspect the current tool schemas. Pass complete inline React/JSX to create_motion_graphic_from_code, exposing editable text and colors. Store code through asset tools only; never modify application source, databases or sandbox restrictions. If the tool is unavailable, ask the user to open the project instead of guessing endpoints.
3. Discover the user's configured and authorized speech tools through the current MiniMax Code Agent. Generate narration and measure its real duration before timing animation and captions. Tool discovery is not successful generation. Explain missing setup, never request secrets in chat or silently switch paid services. Reuse generated files and task IDs; retry imports without generating paid media again.
4. Create or continue a manual-review draft. Create the animation asset, then place it on the timeline. Re-read to confirm imported media. Add narration, captions and available music. Clearly label a silent result when narration is unavailable.
5. Inspect beginning, middle and end using view_timeline_frames, one frame per call. Check text, occlusion, black frames, pacing and margins. Publish the preview with review_edit_session; only applied means changes were applied.
6. After user confirmation, export through the editor. Check the real file's duration, resolution, decoding and audiovisual output, then provide the file and limitations. Report asset creation, preview and export separately.

Example: Create an editable eight-second MiniMax Video title on a dark background with coral accents, without H3, and offer a manual-review preview.
