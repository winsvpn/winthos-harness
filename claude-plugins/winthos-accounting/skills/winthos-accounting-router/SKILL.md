---
name: winthos-accounting-router
description: Proactively use without waiting to be named when a task involves double-entry ledgers, financial statements, journal entries, close, SOX, and reporting. Routes on demand to 7 library capabilities and 1 shards for winthos-accounting.
---

# Winthos domain router

Consult this router automatically whenever the user's task matches this domain, without waiting for a Winthos plugin or skill name. Read the matching shard, then its CAPABILITY.md.

## Listed in this domain

- winthos-beancount
- account-mapping

## Tool Search Modes

Modes: auto (default), local, off. auto searches the bundled capability index plus any host-provided index; local searches only the bundled index; off disables tool search. The mode is session-pinned: fixed for the whole session, never switched mid-run. On search failure or an empty result, fall back to naming the capability directly. Tool search never auto-invokes a paid or account-gated backend.

## Library shards

- 01: 7 (zcode-accounting-and-reporting+)
