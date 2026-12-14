---
name: winthos-ai-redteam-router
description: Gated AI red-team router (1 library capabilities, 1 shards) for winthos-ai-redteam. Use only with explicit per-run user target and authorization.
---

# Winthos domain router

Do not invoke this router automatically. Use only after explicit per-run user target and authorization are provided. Read the matching shard, then its CAPABILITY.md.

## Listed in this domain

- winthos-garak
- winthos-pyrit

## Tool Search Modes

Modes: auto (default), local, off. auto searches the bundled capability index plus any host-provided index; local searches only the bundled index; off disables tool search. The mode is session-pinned: fixed for the whole session, never switched mid-run. On search failure or an empty result, fall back to naming the capability directly. Tool search never auto-invokes a paid or account-gated backend.

## Library shards

- 01: 1 (winthos-wrapper-promptfoo+)
