---
name: winthos-sec-defense-router
description: Proactively use without waiting to be named when a task involves code security review, secret/SAST/container scanning, cloud DevSecOps, and threat intelligence. Routes on demand to 65 library capabilities and 2 shards for winthos-sec-defense.
---

# Winthos domain router

Consult this router automatically whenever the user's task matches this domain, without waiting for a Winthos plugin or skill name. Read the matching shard, then its CAPABILITY.md.

## Listed in this domain

- winthos-gitleaks
- winthos-opengrep
- threat-intelligence

## Tool Search Modes

Modes: auto (default), local, off. auto searches the bundled capability index plus any host-provided index; local searches only the bundled index; off disables tool search. The mode is session-pinned: fixed for the whole session, never switched mid-run. On search failure or an empty result, fall back to naming the capability directly. Tool search never auto-invokes a paid or account-gated backend.

## Library shards

- 01: 55 (winthos-wrapper-trivy+)
- 02: 10 (zcode-aws-agents-for-devsecops+)
