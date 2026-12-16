---
name: lucid
description: Create complete coded explainers, data animations and promotional videos with Lucid inside MiniMax Video, using configured MiniMax Code narration and importing the rendered result for editing.
---

# MiniMax Video · Lucid code video

Lucid 3.1.0 renders deterministic render(t) animations to MP4. Use this for complete coded videos; use code-video for short, editable JSX titles within the timeline, or the user's configured H3 tools for realistic footage. Follow the user's language for screen text, narration and subtitles.

1. Read references/upstream-guide.md and references/engine.md, then the relevant explainer or promo guide. Proceed with already specified topic, duration and style without asking again.
2. Copy template into a separate project folder in the user's workspace. Edit only that copy and preserve source, project.json, narration and rendered output for later revisions.
3. Check Python, Google Chrome and requirements.txt. Install missing Python dependencies only into the project's .venv, on demand. Use the user's explicitly selected regional package index (a CN mirror or pypi.org); never infer region from language or silently switch regions. Do not bundle environments or silently install Chrome.
4. Set voice.provider to mcode. Probe configured MiniMax Code capabilities before narration. Do not automatically fall back to Edge or another service, request secrets in chat or regenerate paid media after import failures. Measure actual narration duration before timing scenes. If unavailable, explain and use the user's recording or an explicitly accepted silent version.
5. Follow the engine workflow, render with tools/render.py --final, inspect checks and delivery facts, and fix failures. Keep the source project and real MP4 output.
6. Target the user's current MiniMax Video project through this plugin's MCP tools. Import the MP4 using import_asset and re-read to confirm. Canvas source remains in the workspace; an imported MP4 is not independently editable graphics layers. Revise source and re-render to change its animation.
7. Place the video in a manual-review draft and call review_edit_session. Never auto-apply or edit databases. Only applied means the project changed. Inspect timeline frames, then export from the editor after confirmation. Report rendering, import, application and export separately. Static frame checks do not prove full playback or listening.

Example: Make an eight-second MiniMax Video title with dark background, coral accents, large type and synthesized music, without H3 or narration. Import it and offer a draft preview.
