---
name: orig-architecture-visualization-deployment-topology-analyzer
description: Map where a system runs, how parts reach each other, and where the single points of failure sit. Use when the user asks for deployment topology, infrastructure mapping, or network and trust boundary analysis.
---

# Deployment topology

**Purpose.** Show where things run and what breaks when one node dies.

## When to use

- The user asks for deployment or infrastructure topology.
- Before a migration, scaling change, or incident review.
- Do not use to probe live systems without authorization. Read local config first.

## Inputs

- Local deploy manifests, compose files, infra config, and environment docs.
- The environments in scope: dev, staging, production.

## Method

1. Read the local manifests and config. List every file used as evidence.
2. List nodes, regions, and environments with their roles.
3. Map network paths, ports, and protocols between nodes.
4. Draw trust boundaries and mark what crosses them.
5. Mark single points of failure, data stores, and their owners.
6. Note scaling and failover behavior as documented, or as unknown.
7. List the unknowns that would need an authorized live probe to resolve.

## Checks

- Every node is sourced from a named file.
- Every edge has a protocol and a direction.
- Trust boundaries are drawn and labeled.
- No secret value, token, or credential is copied into the document.
- Documented behavior is separated from inferred behavior.

## Output

- `docs/arch/topology.md` with a Mermaid diagram and a node table.
- Table columns: node, role, environment, source file, failure impact.

## Failure and refusal

- Manifests absent: deliver a question list and a clearly labeled hypothesis diagram.
- Never present an inferred topology as observed. Never run live probes without authorization.
