# Modifications to copilot-app-impeccable (Apache-2.0)

This library is a modified copy of the upstream Apache-2.0 licensed work. Per
Apache-2.0 section 4(b), this prominent notice states the changes made for the
Winthos free-only distribution. The upstream LICENSE and NOTICE.md are preserved
under licenses/.

Changes:

1. Removed the metered OpenAI `gpt-image-2` image-generation script under `scripts/`
   that POSTs to the OpenAI images generations endpoint billed to the user's key.
2. Made `appendImageGenDirective` in `scripts/context.mjs` a no-op so the skill no
   longer advertises or wires the metered image fallback when OPENAI_API_KEY is set.
3. Replaced the metered image-script fallback in `reference/degraded/asset-producer.md`
   with a local-only refusal/gate message (stop and ask for a local asset or a
   harness-native tool; never call a paid image API).
4. Replaced the metered image-script reference in `reference/visualize.md` with the
   harness-native local-only image tool, removing the last metered image-script reference.
5. Removed inert metered-API wording from `reference/visualize.md`,
   `reference/new-work.md`, and the availability comment in `scripts/context.mjs`;
   each modified file carries its own line-1 modification notice.

These changes remove metered, account-gated image generation. All other upstream
content is preserved. This notice does not grant a license for authored Winthos content.
