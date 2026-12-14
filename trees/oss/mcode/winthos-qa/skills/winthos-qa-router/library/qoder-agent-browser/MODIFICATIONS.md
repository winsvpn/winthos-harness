# Modifications to qoder-agent-browser (Apache-2.0)

This library is a modified copy of the upstream Apache-2.0 licensed work. Per
Apache-2.0 section 4(b), this prominent notice states the changes made for the
Winthos free-only distribution. The upstream LICENSE is preserved under licenses/.

Changes:

1. Removed the two account-gated paid cloud sub-skills (Vercel Sandbox microVMs and
   AWS Bedrock AgentCore cloud browsers); their sub-skill directories are dropped
   during OSS emission.
2. Removed the `agent-browser skills get` instructions for those two paid cloud
   sub-skills from `skills/agent-browser/CAPABILITY.md` and `skills/core/CAPABILITY.md`.
3. Removed the Vercel Sandbox / AWS Bedrock AgentCore trigger clause from the
   agent-browser description and the generic cloud-providers mention from its feature
   list, so the shipped text no longer advertises the removed paid cloud skills.

Each modified CAPABILITY.md carries its own line-1 modification notice. All other
upstream content is preserved. This notice does not grant a license for authored
Winthos content.
