---
name: frontend-design-implementation
description: Implement or polish a frontend flow with a coherent visual direction, using project design rules and on-demand page design references.
descriptionZh: 实现或优化前端界面，沿用项目设计规范，并按页面用途读取视觉设计参考。
---

# Frontend design implementation

1. Read the acceptance criteria, approved mock or project `DESIGN.md` if provided, and the applicable project rules. Find the closest existing screen and reuse its components, typography, and tokens where they fit. For a new project or surface without an approved visual baseline, select one default from the table based on what users mainly do, then read it relative to this skill's directory before implementing. For a product with both public and signed-in pages, choose a shared visual baseline for the primary workflow and use the other profiles' layout guidance only where it serves that workflow. Raise unresolved visual decisions through the Team Leader when they materially change the outcome.
2. Set a visual hierarchy tied to the real content. Decide the page's focal point, type roles, spacing rhythm, and accent usage before styling components. Use the project's token or variable conventions. Build the main path, meaningful UI states, and responsive behavior through the normal entry point. Preserve keyboard access, visible focus, and accessible names.
3. For a new or substantially redesigned surface, use [Visual review](references/visual-review.md) to check the rendered result. For a small change, check the affected states and the closest existing screen. Use the actual browser or app when available, and include observations and verification gaps in the handoff.

## Design references

| Primary user task | Reference |
| --- | --- |
| Understand a product and decide whether to try it | [Product-led landing page](references/product-marketing/DESIGN.md) |
| Operate, monitor, or manage records in a product UI | [Quiet workspace](references/product-workspace/DESIGN.md) |
| Read, browse, or understand long-form content | [Paper editorial](references/editorial-content/DESIGN.md) |
| Browse a catalog, compare options, or choose an item | [Image-led catalog](references/storefront-catalog/DESIGN.md) |

Use the selected profile's palette, type scale, spacing, and component rules as defaults. Honor any visual direction the project already establishes. Carry those decisions across the workflow, use the product's own identity and assets, and mention the chosen profile in the handoff.
