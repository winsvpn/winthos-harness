# Image model

The model generates images from text and edits images with references. One model serves
both, and any request with a reference image takes the edit path.

## Parameters and defaults

Generation settings follow the [text-to-image API](https://platform-pre.xaminim.com/docs/api-reference/image-generation-h3-generations)
and [image-editing API](https://platform-pre.xaminim.com/docs/api-reference/image-generation-h3-edits).
For `connector__matrix__generate_image`, wrap independent requests in `requests`; the generation
fields belong to each item. The runtime supplies model selection and transport.

| Field | Meaning and accepted values |
| --- | --- |
| `requests` | List of independent requests. Use separate items for different prompts. |
| `prompt` | Required, non-empty text; up to 32,000 Unicode characters after trimming surrounding whitespace. |
| `reference_images` | Optional ordered list of 1–16 images. Each entry has a `url` from an upload or asset URL in the current environment, and an optional `mime_type` matching the file. Omit for text to image. |
| Reference files | JPEG, PNG, WebP, HEIC, or HEIF; at most 64 MiB each; each side 128–8192 pixels; long side at most four times the short side. |
| `aspect_ratio` | Optional; defaults to `auto`, chosen from the content and references. Also accepts `X:Y`, with X and Y integers from 1 to 300 and a ratio from 1:3 to 3:1, inclusive. |
| `area` | Optional; `1K`, `2K`, or `4K`, targeting about 1024², 2048², or 4096² pixels. Defaults to `4K`. Can be used independently of `aspect_ratio`. |
| `n` | Optional integer from 1 to 10 per request; defaults to 1. Each image is a separate file. A grid or sheet of panels is one image. |
| `output_format` | Optional; defaults to `jpeg`. Keep the default or explicitly set `jpeg`. Set `png` only when the user explicitly requests PNG. `jpg` and `jpeg` are equivalent, and the response reports `jpeg`. |
| `output_file` | Optional base filename. Choose an unused name; the service supplies the extension and appends `-1`, `-2`, etc. for multiple images. |

Choose the aspect ratio from the request and its purpose, such as `3:4` for a portrait cover, `9:16`
for a phone wallpaper, or `16:9` for a slide cover. For an edit that keeps the base image's framing,
use its ratio when supported. Otherwise, let the service choose. Keep the default area unless the
user asks for another tier, and request only the number of images the user wants.

Leave optional parameters at their defaults unless the request calls for a specific setting.
Use JPEG by default for high visual quality and fine detail with manageable file sizes. PNG files
are much larger. Generate and return PNG when the user explicitly requests it; otherwise use JPEG.

For example, a text-to-image request using the defaults:

```json
{
  "requests": [
    {
      "prompt": "3D render of a lamplit bookshop on a rainy evening, with a navy and amber palette.",
      "output_file": "rainy-bookshop"
    }
  ]
}
```

## Prompt craft

Follow the [prompt preparation rules](../CAPABILITY.md#prepare-the-prompt) when deciding how much
visual detail to add.

- **Visual style.** Follow explicit style requirements and designated style references, and carry
  forward established choices. When the user names no style, add none; the model chooses it from
  the content and the pictures. Express reference-based style requirements by picture number.
- **People and subject.** Describe requested changes in the user's terms and identify the subject
  by picture number when needed.
- **Annotations.** Use construction lines and handwritten directions as guides. Include annotations
  as visible marks or lettering in the finished image only when the user requests them.
- **Posters and storyboards.** Pass on the hierarchy, copy, and panel contents the user gives. When
  the user leaves the panels to you, write each panel's subject and action.
- **Facts and data.** For new content, use the exact names, figures, and steps from the user's
  material or the sources the task requires. For information carried over from an image,
  point to the source picture.
  When the brief asks the model to work out an answer from the supplied material, describe the task
  instead of the answer. For a new chart, give every supplied value and the specified axis range.
  For icons, routes, and schedules, pair each item with its label.
- **Positions.** Preserve compass directions specified by the user or source. Use image-relative
  terms for positions in the frame. Translate between the two only when the viewpoint fixes
  their relationship.

## Prompt examples for each job

The model follows layouts, structures, and reasoning described in plain language, so the examples
below show how a request can read rather than a format to fill in. For a detailed brief, carry all
its requirements into the English prompt and attach the pictures in the order it names them.

### Many pictures in one image

One request returns the whole sheet as a single image. The layout can be anything the brief
describes: a regular grid, a row of steps, a comic page with panels of different sizes, round,
triangular, or irregular frames, insets inside a larger picture, bands that blend into one another,
or a free collage. Give the layout and panel order or story. For a grid, specify each panel's aspect
ratio. Describe recurring characters once or refer to their source picture. Set `aspect_ratio`
when the layout fixes the overall shape. Use separate sheets when the user requests them.

> Use Picture 1 as the first panel and continue the scene in eight more shots, as a 3×3 storyboard
> on one 16:9 canvas: panel 2, a medium close-up of her speaking; panel 3, his reverse shot as he
> listens; …

> A time-slice photo of a fishing harbor from one fixed camera on the opposite hillside, divided
> into five vertical bands that move from dawn to night and blend softly at their edges.

### Layout and lettering

The model sets out posters, cards, documents, charts, and diagrams with the hierarchy, positions,
and exact copy the brief gives, in any language.

The user asks for “做一张 3:4 极简产品海报，纯白背景，下方放一个大柠檬，切片间写‘酸得清醒’”.

> Make a 3:4 minimalist product poster with a pure white background. Put a large lemon at the
> bottom and write “酸得清醒” between its slices.

> A vintage 1890s United States patent sheet for a robotic arm, with numbered callouts, the title
> block, and inventor and witness signatures.

### Reasoning

The model works out what the brief asks from the supplied material and draws the result. Describe
the task, not the answer, and add only facts the model cannot see, such as the text of a linked
page.

> Split all the ingredients in Picture 1 evenly into two sandwiches with the same layers in the
> same order, cut each along one diagonal, and pack them into the two boxes shown.

> From the flat paper net in Picture 1, show the model fully folded, following its fold marks and
> tabs, as a studio product photo at a three-quarter view.

### Transforming a whole image

The model changes the style, medium, light, season, or finish of a whole picture while keeping its
composition and structure.

> Render the interior in Picture 1 as a photoreal view with real materials and daylight.

> Redraw this live-action still as realistic 2D animation.

### Clean-up into a final version

The model turns photographed, cluttered, or damaged material into a clean version with the same
content.

> Turn the four pages in Picture 1 into flat, evenly lit scans arranged upright in one row.

### Precise edits

The model changes what the brief names and keeps the rest of the picture as it was.

> Show both gates in Picture 1 open inward by 90°.

> Change the material of the red paper ribbon in Picture 1 to satin.

### Compositing

The model places people, products, and logos from the references into a new picture and keeps
their identity, shape, color, and lettering.

> Place the cup from Picture 1 on a desk beside a laptop and sticky notes in morning window light.

> Change the view outside the window in Picture 1 to a moonlit snowy forest.

### Graphic design

The model designs logos, wordmarks, icon sets, packaging, and interface boards in any look, and
keeps a set consistent.

> An original logo for a local bakery: clean, vector-like shapes, a strong silhouette, balanced
> negative space, and flat color that reads at small and large sizes, on a plain background.

For a transparent result, ask for a plain background that contrasts with the design; the
transparent workflow removes it.
