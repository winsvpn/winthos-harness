---
name: every
description: Schedule or manage recurring work using the app's built-in tools.
argument-hint: "[cadence] [task]"
---

# Schedule work

- Use `get_session_automation` and `save_session_automation`. Follow their current schemas and this session's scheduling rules.
- Use the task and cadence after `/every` or `/schedule`. Ask only for missing details.
- In a workspace session, chat, or Side chat, schedule this conversation with its existing context. Check its current schedule before replacing it.
- In a Project, use Project-owned scheduling. Let the tool create a dedicated child by default; use `inline: true` when the work belongs in this conversation.
- Use minute intervals, daily, weekly, one-time, or five-field cron schedules as needed. Calendar schedules use the computer's local time.
- For changes or removal, read the existing schedule first and use its returned ID where required. For pause or resume, point to the schedule's switch in the app.
- Don't create app-wide Automations, shell loops, or external schedulers unless explicitly requested. If session scheduling is unavailable, say so.
- Keep the confirmation short. Don't repeat details already shown by the app.
