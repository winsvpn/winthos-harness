---
name: winthos-sec-offense-router
description: Gated offensive router (4 library capabilities, 1 shards) for winthos-sec-offense. Use only with explicit per-run user target and authorization.
---

# Winthos domain router

Do not invoke this router automatically. Use only after explicit per-run user target and authorization are provided. Read the matching shard, then its CAPABILITY.md.

## Listed in this domain

- winthos-offensive-run
- winthos-nuclei
- winthos-strix

## Tool Search Modes

Modes: auto (default), local, off. auto searches the bundled capability index plus any host-provided index; local searches only the bundled index; off disables tool search. The mode is session-pinned: fixed for the whole session, never switched mid-run. On search failure or an empty result, fall back to naming the capability directly. Tool search never auto-invokes a paid or account-gated backend.

## Library shards

- 01: 4 (winthos-wrapper-redamon+)
