# Image-led catalog

Use for collections where item images and a few comparable attributes help users choose, such as products, places, or projects. Make the item easy to assess before adding promotional detail.

| Role | Starting value |
| --- | --- |
| Canvas, secondary surface, separator | `#FBFAF7`, `#F1EFE9`, `#DED9CF` |
| Text, metadata, action | `#232822`, `#555E50`, `#386141` |
| Primary action and its text | `#386141` fill with `#FFFFFF` text |
| Page heading, item title, metadata | System sans at 36/42 semibold, 16/22 semibold, 14/20 regular |
| Grid and images | 1200px max width, 24px gutters, 4:3 image crop, 10px image radius |

- Put search, a short list of relevant filters, and the results count near the top of the collection. Keep filter state visible and give users a way to clear it.
- Use consistent crops for comparable images. Align title, the most useful attributes, and price or availability so users can scan across a row. Keep card backgrounds quiet and use whitespace between items.
- Plan for long titles, unavailable items, missing images, no results, and loading. Use a simple labeled placeholder when there is no suitable image. On compact widths, choose column count based on the width needed for the item details.
- Use one prominent action on an item detail view. Keep optional controls independently keyboard-accessible and label them with the object they affect.

For a library catalog, show cover, title, author, and availability in consistent positions. Prefer a plain cover placeholder with the title when a cover is unavailable.

Design reference: [VoltAgent's Airbnb analysis](https://github.com/VoltAgent/awesome-design-md/blob/main/design-md/airbnb/DESIGN.md) informed the visual emphasis on imagery and comparable metadata. The palette and card patterns are specific to this profile.
