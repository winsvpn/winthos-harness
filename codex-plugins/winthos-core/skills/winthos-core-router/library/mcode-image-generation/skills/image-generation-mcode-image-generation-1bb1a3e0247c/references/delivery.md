# Execute and deliver a batch

Start here with a [validated request](preflight.md).

Use `mcode-tools upload_temp_url` for a local file and `mcode-tools get_asset_url` for an existing Drive
image with a verified `node_id`. Use the returned URL, refreshing expired URLs from the same source.
The order in `reference_images` must match the prompt. Stop if a required reference cannot be resolved.

Write the [prepared request](model-spec.md) to a workspace JSON file and make one submission with the Bash tool.
Set the Bash input `timeout` to `600`.

```bash
mcode-tools connector call connector__matrix__generate_image --args-file image-request.json
```

## Keep the receipt

Keep the complete, unmodified stdout of the generation command in its tool result so Desktop can
associate each delivered file with its Drive node and the user's watermark settings. Run the generation
command by itself. If using `run_code`, return the Bash output directly from that call.

```js
const result = await tools.bash({
  command: "mcode-tools connector call connector__matrix__generate_image --args-file image-request.json",
  timeout: 600,
});
return result.output;
```

Treat a successful image as a `success_items` entry with a `node_id` and `file_name` in a `code: 0`
response. Read `failed_items` and `total_failed` even when `code` is zero. Identify each failed image by
`index` and `image_index`. Report a rejected batch or a timeout with the returned reason, where available.
If the receipt is missing or the outcome is uncertain, check the original submission and report any
unresolved outcome before submitting again.

## Handle failures

Apply these rules to failed items only and deliver any successful items in the batch.

- **Safety or moderation rejection**, including `err_code: 451`: end the attempt for the affected
  item and report the reason the tool returned. Do not automatically resubmit, rewrite the prompt,
  change the style or references, or switch tools or methods to get the rejected request through.
  This applies even when the error suggests rephrasing and retrying. Do not probe filter thresholds
  or save bypass strategies in memory. A later request for a materially different, permitted
  alternative is a new task subject to the same safety requirements.
- On a **quota, balance, or payment rejection** (including `err_code: 402`), stop work on the
  failed item for this turn. Report the returned reason and next steps, then wait for the user's
  reply. Retry only when the user asks and the blocking condition has changed. Wait for the user
  to choose a specific alternative before looking for tools, setting it up, or trying it, even
  for a free local edit. Repeating the original request does not authorize a change of method.
- **Timeout or interrupted call**: verify the original submission's outcome before submitting again.
- **Other failures**: retry the failed item once only after correcting an actionable cause, then
  report anything that still fails.

If a download fails or a URL expires, retrieve the same image from its original node without
generating another image.

## Complete successful results

After image generation or editing succeeds, proceed directly to delivery of every
successful image, including all intermediate images.

Do not initiate any verification or validation of the generated results: do not
inspect the images, run checking scripts, or call other tools to check the output.
For image generation and editing, a successful tool result with returned asset
references is sufficient evidence to proceed to delivery. Do not add an
acceptance checklist, image inspection, verification script, or render-and-inspect
round before delivery unless the user explicitly requested that check for these
images in the current task.

Further tool use is limited to fetching, downloading, or delivering the returned
assets, and completing other operations explicitly requested by the user.
Review or verification is allowed only when specifically requested for the generated
results in the current task. General quality requirements or verification preferences
do not constitute such a request.

If the user requests background removal or a transparent background, call the dedicated
background-removal tool and deliver both the source image and the transparent result. Otherwise,
deliver the generated images directly without adding checks or post-processing on your own.
If further processing produces a different image, deliver both the original generated image and
the processed result. Label intermediate and final results clearly. A later failure must not hide
an earlier success.
Delivery completes the generation step; an additional visual acceptance stage is not part of it.

Requirements such as correct spelling, clean layout, exact placement, or preservation do not
authorize a review, self-directed correction, or extra candidates.
Do not turn your own design choices into additional acceptance criteria. Use the successful receipt
to identify and deliver the returned asset directly.

Do not inspect, zoom in, crop, run OCR, or compare generated images before delivery unless the user
explicitly asks for a review. Do not denoise, recolor, composite, add text, regenerate, or export
extra variants unless the user asks for that change. Requested changes must use the image model;
never implement them with code or another editor.
Keep the user's pixel-level preservation requirements in the generation prompt. They do not
authorize OpenCV, a custom repair script, compositing, or a different editing pipeline.
Do not delete successful assets as part of choosing a preferred result.

When the user asks for a review, compare once and report what you see; review alone does not
authorize another generation. When the user asks for a correction, use the image model to make the
requested change and deliver the returned image without another review-and-fix cycle. Keep the final
reply brief: report the images generated and any failed items. Do not claim that visual quality or
requirement compliance was verified unless that review was actually performed.

If some images in a batch succeed and others fail, deliver the successful images and apply the
[retry rules](#handle-failures) to failed items only.

## Make a transparent image

For a new transparent image, generate it on a plain contrasting background. For background removal
from an existing image, use that image directly. Use the dedicated background-removal tool to
produce the transparent image.
Download the source if needed and upload it with `mcode-tools upload_temp_url`.
Make one call with the Bash `timeout` set to `600`.

```bash
mcode-tools connector call connector__matrix__remove_image_background --args '{"image_url":"<temp_url>"}'
```

Keep this stdout as a receipt too. Treat its `node_id` and `file_name` as the final deliverable and
deliver the cutout by the rules below. Each transparent result must come with both images, clearly
labeled: the source with its background and the transparent image. Also deliver every other image
produced by the generation tool during the task.

If background removal fails, deliver the source image and report the unfinished operation.
Apply the failure rules above to background removal, reusing the source without generating it again.

## Deliver the images

- **Desktop or SSH.** Obtain a fresh download URL with `mcode-tools get_asset_url <node_id>` and save the
  original image in the workspace root with the receipt's exact `file_name`. For an alternate
  destination, copy the original to it and deliver the copy with the same `node_id`.
- **Cloud.** Deliver an unmodified Drive original with the receipt's `commit-id-<node_id>` source. When
  the user needs a workspace file, download it there. Deliver a modified image as a workspace file with
  its own path.

Keep original files and node identifiers paired. Deliver files with added text, restored codes, or
changed dimensions as workspace files with their own paths. Use the original `node_id` for the
original download and identical copies. Use the matching delivery form outside a code fence.

```xml
<deliver-assets>
<media src="<saved-file-path>" type="image" node_id="<node_id>" />
</deliver-assets>
```

```xml
<deliver-assets>
<media src="commit-id-<node_id>" type="image" />
</deliver-assets>
```
