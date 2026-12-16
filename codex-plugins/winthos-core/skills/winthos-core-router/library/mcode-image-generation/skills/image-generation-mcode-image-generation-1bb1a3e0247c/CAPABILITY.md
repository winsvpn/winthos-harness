---
name: image-generation-mcode-image-generation-1bb1a3e0247c
description: >-
  Generate and edit images. When the requested deliverable is a new or edited image,
  load this skill as your first tool call. Also reconstruct or transform images,
  even for precision-sensitive work, lettering, and pictures that need reasoning;
  the model works out the content from the inputs itself.
---

# Generate and edit images

Use `connector__matrix__generate_image` for new images and edits that change image content.
Read [model-spec.md](references/model-spec.md) before preparing a request for parameters, defaults,
model limits, and prompt guidance.
Preserve the user's visual intent, source images, and requested specifications through delivery.

This skill applies when the deliverable is an image. When the user wants text instead, such as a
translation, a description, or details read from an image, read the image and answer in text
yourself.

## Only the image model makes images

Use the image model whenever the user wants an image designed, created, or changed. Every image you
deliver comes straight from the image model, or from a dedicated tool this skill names, such as
background removal. This holds for pages full of text, for work that demands pixel-level
preservation or other precision, and when the model got it wrong last time. The model handles
typography, placement, layout, and counts.

- Never use code, image editors, or compositing tools to make, change, or combine an image, such
  as laying out a page with HTML or SVG, pasting in a face or text, joining separate results into
  one sheet, or cropping, recoloring, or upscaling.
- Send the user's original images as they are, not crops, mirrored copies, or merged boards.
- Do not open the results to check them. Checking leads to second tries, extra versions, and code
  fixes that the user did not ask for. Deliver what the model returned by the
  [completion and delivery rules](#execute-and-deliver).
- When the user says a result is wrong, send the image model a new request; never fix it with code.

## What the model does in one call

Each item below is a kind of job the model finishes in a single request. The examples show typical
uses, not a complete list.

- **Many pictures in one image.** Grids, storyboards, comic pages, icon, sticker, and sprite sheets,
  comparisons, step-by-step guides, and tables or layouts with small illustrations. The model draws
  the whole sheet in one pass, with its frames, captions, numbers, arrows, and connecting lines, and
  keeps recurring characters, products, style, lighting, and background consistent from panel to
  panel. For example, one screen that walks through a process step by step or a motion frame by
  frame, or a board that shows a brand's logo, key visuals, and variations together.
- **Layout and lettering.** Posters, covers, infographics, charts, plans, schedules, resumes, and
  labels, with copy in Chinese, English, and other languages, placed in the hierarchy the prompt
  gives. For example, a page whose headline, body copy, and images follow a clear hierarchy, or a
  diagram whose parts carry labels and numbered callouts.
- **Reasoning.** It reads the documents, exam sheets, papers, plans, maps, photos, and annotated
  sketches the user supplies, works out what the brief asks, and draws the result. Pass the problem
  through instead of solving it yourself. For example, an answer or result worked out from the
  material and drawn in place, or a view or finished form inferred from a drawing, map, or flat
  layout.
- **Transforming a whole image.** It changes the style, medium, lighting, season, or level of finish
  while keeping the composition, the structure, and how the objects relate. For example, a photo,
  sketch, or model screenshot re-rendered in another style or finish, or the same scene moved to
  another season, time of day, or light.
- **Clean-up into a final version.** It turns photographed, cluttered, or damaged material into a
  clean version with the same content. For example, photographed pages as flat, ordered scans, or a
  blurred, faded, or damaged photo restored to a clear one.
- **Precise edits** to light, viewpoint, objects, materials, lettering, and layout. Send these edits
  to the model with the user's preservation requirements, including pixel-level consistency when
  requested. For example, one object, word, or material changed while the rest stays, or the canvas
  extended to a new ratio around unchanged content.
- **Compositing.** It places people, products, logos, and other subjects from the references into a
  new picture, keeping their identity, shape, color, and labels, and matching light and perspective.
  It also cuts, nests, and rearranges shapes taken from the references. For example, a product,
  person, or logo placed into a new scene or onto a surface it follows, or parts of several pictures
  cut and recombined into a new arrangement.
- **Graphic design.** Logos, wordmarks, icon sets, packaging, and UI boards, in flat, vector-style,
  or any other look, consistent across a set. For example, a brand mark or wordmark, or a family of
  icons, packaging, or screens that share one visual language.
- **Styles** such as pixel art, vector-style logos and icons, technical illustrations, and
  texture maps.

An image made of many smaller pictures is still one image for the model, and one request returns
it finished. Edit an existing one as a whole, build one from several references in a single
request, or create one from text alone, such as a five-day weather forecast. Do not split the work
into parts and assemble them. In the prompt, name the layout and, for a grid, each panel's aspect
ratio, such as a 3×3 grid of 16:9 panels. Keep recurring characters and the style consistent with
the references that supply them, or describe them once when there are none. Then describe each
picture in reading order, or tell a short story for the model to lay out.

## Keep the requested scope

Match your actions to the user's intended outcome. Do not expand a request for information into
creating or modifying artifacts.

Keep the total number of images within the user's request, including any delegated image tasks.
Generate one version per requested image or edit by default. If several approaches could work,
choose one before generating. Previews and extra versions require an explicit user request, even
when you generate them only to compare results and deliver just one.

For a prompt-only request, apply the relevant guidance and return one prompt unless the user asks
for variants. Follow the same [prompt rules](#prepare-the-prompt) and, if suggesting settings, give one
compatible parameter set from [model-spec.md](references/model-spec.md). Deliver the prompt before reference search, Connector discovery, upload,
or generation, including test renders or a separate verification task to evaluate the prompt.

## Resolve the inputs

Resolve the intended result and reference roles from the conversation. Apply the user's later
corrections to the relevant earlier requirements and remove conflicts introduced by your own
additions. Ask a focused question when essential information is missing or an unresolved conflict
would change the result. Retrieve required source text when available; ask when it cannot be
obtained.

When the task needs a specific public person, IP character, place, product, logo, or other identifiable
subject whose visual reference is missing, tell the user which reference is missing. Recommend
that they provide a suitable image, and offer to search for one. Wait for their reference or choice
before searching; an explicit request to search already establishes that choice.

If the user chooses search, use the host's image-search tool (`search_images` when available).
Use `mcode-tools-master` for discovery and the current tool schema.
Check what each existing reference supplies and search only for the missing subject. This applies
to both generation and editing. Keep the user's references authoritative for the subjects and
aspects they provide.

Prefer reliable sources, including official sources. For each missing subject, select the single
reference image that best matches the requested subject, version, and intended use, with clear
relevant visual details. The one-image limit may be relaxed for a style the user requests when
useful. Use the source context and inspect search candidates as needed to make this selection.

Use the selected references alongside the user's relevant inputs and proceed to generation without
asking the user to choose or approve search results. This also applies to replacement selections
within the search scope the user already approved.

For private subjects, unavailable image search, or unreliable or materially ambiguous search
results, ask for the missing reference or clarification. Respect an explicit request not to search.
Keep the user's original source references and stay within the model's input limit; resolve a
narrower set with the user if needed.

## Choose the workflow

Choose after input preparation, using the intended result and the selected materials.

For revisions of an image generated from references, use the original references and the updated
brief by default. Continue editing a previous result when the user's intent is to retain and
modify that image. Determine this from the conversation and ask when the intended approach remains
unclear. Use the version the user selects, even when there is a newer one. When editing a generated
result, retain the original references needed for identity or other source details and state each
input's role.

- **Text to image.** Create a new image from the user's description when no reference images are
  needed after input preparation.
- **Generate from references.** Create a new image using the selected source images and the current
  brief. Read [reference-generation.md](references/reference-generation.md).
- **Edit.** Modify a specific image the user wants to retain, preserving content outside the
  requested changes. Read [edit.md](references/edit.md).

Any request with reference images uses the service's edit path. The prompt specifies whether each
image supplies the base to preserve or reference material for a new composition.

For a standalone cutout or enhancement, use the dedicated image tool. For a combined request, use
the generation tool for the content change, then apply the dedicated operation to its result. Check
that both tools are available before submitting. If a dedicated operation is unavailable, explain
the limitation and ask before substituting a generative edit.

For a transparent image, use the [background-removal workflow](references/delivery.md) during execution. Deliver both the
source image with its background and the transparent result.

## Prepare the prompt

Write each `requests[].prompt` in English. Reuse the user's English wording or translate their
request faithfully. Keep names, identifiers, numbers, and requested on-image copy as supplied.
Use `Picture 1`, `Picture 2`, and so on for image references, without a translated label.

Do not write a negative prompt. A negative prompt lists things the model should avoid generating,
either in a separate field or in the main prompt. Keep any constraint the user gives with the
request it applies to.

For edits, point to the target and state the requested change. Extra detail can make the edit
less faithful. The model may alter a feature you meant to preserve or exaggerate a style cue you add.
Do not describe the source scene, even when restyling the whole image. Pass on a broad visual
goal as given. Leave specific visual choices to the image model unless the user asks for them.
State any explicit preservation requirement once. Do not list unchanged details. If needed,
end with “Keep the rest of the image unchanged.”

Keep the whole prompt concise. For anything an input image already shows, use a short reference
to the subject or aspect you want to use. Do not describe its appearance. For text-to-image
requests, or when the user asks to add something missing from all references, add only enough
detail to convey the intent.

Read [model-spec.md](references/model-spec.md#prompt-craft) for detailed prompt guidance.

Send the selected images in their original form. Number them in `reference_images` order. Add a
minimal pointer only when needed to identify the target.
Inspect images only when needed to resolve a material ambiguity, and ask if it remains unresolved.

Do not transcribe unchanged text from the source image. When the user provides words to put
in the image, quote them exactly. Write new text or specify its layout only if the user asks.
For a translation, name the target language.
Read [text.md](references/text.md) when the result depends on preserving, adding, changing, or
excluding text. Use the intended purpose to choose output settings.

Read the links the user provides. When the user requests new factual content, look up any missing
current or specialized facts it requires, such as dates, prices, weather, or specifications.
Let the image model work out answers from the supplied material. When the requested composition
specifies a ratio, match it in the output settings.

For a revision, use the selected inputs, carry forward the requirements still in effect, and
express the intended change without preserving the content the user wants corrected.

## Check and submit the request

Apply the applicable safety requirements before submission. For permitted requests, preserve the
user's subject, clothing, style, and intended changes; do not add speculative restrictions to
anticipate a possible filter response. If the request cannot be fulfilled under those requirements,
explain the limitation directly. Generate a permitted alternative only when the user requests it.

Load `mcode-tools-master` for CLI mechanics. Use the order in this skill for the image workflow.
Use [model-spec.md](references/model-spec.md) for all parameters and defaults.
Read [preflight.md](references/preflight.md) to check the prepared request against the live tool schema.
Preserve the user's explicit choices and resolve invalid or incompatible parameters before submission.

Submit the request as soon as it passes these checks. Do not ask the user to confirm the image
count, size, or cost. Ask when an essential input is missing or the request is ambiguous enough to
change the result.

## Execute and deliver

Read and follow [delivery.md](references/delivery.md) before execution to upload inputs and submit
the batch. Preserve the full generation receipt, deliver successful images directly in the runtime's
format, and report failed items.

After image generation or editing succeeds, proceed directly to delivery of every
successful image, including all intermediate images. Do not inspect the images, run verification
scripts, or generate more images to check the result on your own.

State assumptions that affect the result. If the Connector is unavailable, explain the limitation
and provide the prepared prompt when it can help the user continue.
