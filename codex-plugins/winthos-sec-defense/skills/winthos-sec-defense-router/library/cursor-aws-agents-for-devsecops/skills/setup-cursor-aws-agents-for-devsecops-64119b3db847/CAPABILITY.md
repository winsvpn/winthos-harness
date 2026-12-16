---
name: setup-cursor-aws-agents-for-devsecops-64119b3db847
description: Set up the AWS DevOps Agent and AWS Security Agent connections. Use when the user says "set up", "configure", "connect", or when MCP tools are missing.
---

> Notice of modification (Winthos distribution, 2026-12-14): Modified from upstream Apache-2.0 source for the Winthos free-only distribution (generator content rewrite). See MODIFICATIONS.md and THIRD_PARTY_NOTICES.md (Apache-2.0 section 4(b)).

# Setup

Run these skills in order:

1. Invoke the `setup-devops-agent` skill to configure the DevOps Agent MCP connection.
2. Invoke the `setup-security-agent` skill to configure the Security Agent workspace (agent space, IAM role, S3 bucket).

If the user only needs one agent, run only the relevant skill.
