---
name: seat-handoff
description: Hand the current Claude Code session over to a fresh background session that continues the same work. Use when the user says "hand off", "move to a new session", "席替え", "引き継いで新しい席へ", when the conversation has become long or was just summarized, or when the seat-handoff plugin suggests it after a summary. Writes a handoff note first, starts the next session with `claude --bg`, waits for its "ready" message, and only then tells the user the old session can be closed.
---

# seat-handoff: move the work to a fresh session

A long conversation gets slow and, once it is summarized, loses exact wording and small decisions. This skill moves the work to a new session **before** that happens, and keeps the old session alive until the new one confirms it has taken over.

Everything below happens on the user's computer. Nothing is sent anywhere except the messages between the two sessions on this machine.

## Before you start

- Ask the user once: "Shall I move this work to a new session?" Proceed only on a yes. (If the user asked for the handoff, that is the yes.)
- Decide the new session's name: the current name plus `-2` (or the next number if it already ends in `-N`). Example: `docs-work` → `docs-work-2` → `docs-work-3`.

## Steps

1. **Write the handoff note** to `HANDOFF.md` in the working folder (create it if missing; if it exists, update the top section and keep older sections). Write it so that a reader with no memory of this conversation can continue:
   - What the work is for (one line) and where it stands now
   - What is decided, with the user's own words for each decision and when it was given
   - What is in progress and the exact next step
   - What the next session must **not** do without asking the user (anything outward: publishing, sending, deleting)
   - Files that matter, as full paths
   Write the user's words from what you still remember in this conversation. Do not read the conversation transcript file.

2. **Start the next session in the background** with the Bash tool:

   ```
   claude --bg --name <new-name> "Read HANDOFF.md in this folder and continue the work. When you have read it and can continue, send '<old-name>' the message: ready."
   ```

   Run it in the same working folder. The command returns at once; the new session keeps running in the background. `claude agents` lists it.

3. **Wait for "ready".** The new session sends it with SendMessage. Do not tell the user to close anything before it arrives. If it does not arrive within a few minutes, run `claude logs <new-name>` and tell the user what you see.

4. **Report to the user** in plain words:
   - the new session's name
   - how to talk to it: `claude attach <new-name>` (or open it from `claude agents`)
   - that this old session can be closed now, or kept a little longer to answer questions from the new one

## Notes

- Keep the old session until the new one has said "ready". The old session still holds the full conversation; the note is only a summary.
- Questions from the new session arrive as messages. Answer them with SendMessage (the separate reply-reminder plugin can remind you if you forget).
- If `claude --bg` is not available in the user's Claude Code version, tell the user and stop; do not start sessions any other way.
