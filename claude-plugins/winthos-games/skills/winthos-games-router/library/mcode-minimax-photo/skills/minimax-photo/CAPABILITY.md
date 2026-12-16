---
name: minimax-photo
description: Create and edit images in MiniMax Photo, including reference drawing, layers, selections, color adjustments and PTC scripts that combine editor tools. Use when the user asks for this editor or edits to its artwork.
---

# MiniMax Photo

Turn natural-language requests into visible, undoable edits. Keep the user's chosen model and output requirements. Users do not need tool names, editor IDs or code. Reply, name new artwork and explain results in the user's current language unless they request another language.

## Choose an approach

- Inspect the attached reference and current artwork. Identify what to preserve and change. Enlarge a crop only when an unclear detail affects an editing decision. Do not import a reference into the canvas or create an image brush merely to observe it; import when compositing or changing its pixels.
- Use a direct command for a simple edit. Plan related operations and run them sequentially in one PTC script when possible. Split only when an intermediate preview is needed or execution limits require it.
- Use editor commands for paths, layers, selections and adjustments. For image generation or semantic editing, use the Host's available image-model tools and return the result as described below. Do not substitute a generated finished image for a requested visible drawing process.
- Create a new document for new artwork. Preserve unrelated content when editing; prefer separate layers. Choose composition and brushwork from the current reference, not a fixed subject template.

## Return generated or edited images

If an in-app request contains an image-task `requestId`, call `get_image_request({requestId})`, use the Host's image tools, save the result as a local PNG, then call `submit_image_result({requestId,imagePath})` with the same image-task ID. This ID is not an editor-command UUID. After submission, the result appears in the app's result list; opening it creates new artwork. Saving a file or displaying it in chat is not result submission.

This flow needs neither PhotoCraft local-file commands, the clipboard nor UI automation. Direct layer/brush edits that do not use an image model can skip image-result submission. If there is no image-task ID, do not invent one; use editor tools or the Host's supported attachment delivery.

## Connect and discover tools

Open the exact plugin ID `minimax-photo` through the Host's Mini App opening tool **in the current session**, then use `editor_list` and `editor_inspect` to confirm the editor, artwork and `version`. The old `retouch-lab` plugin is not this plugin. Do not select another session's editor by list position, recency or engine type. With multiple editors, inspect the current MiniApp page's HTML `data-photo-editor-id` attribute using the Host browser tool, match it exactly to `editorId`, then check the document. Visibility/focus fields do not prove session ownership. Resolve ambiguity before modifying anything.

Use `photo_call` with `method:"commands"` and a relevant `args.filter` to discover only the command schemas needed. Do not routinely retrieve the entire catalog. Pass `params` as an object, numbers as numbers, and `{}` rather than an empty string. Diagnose incorrect input types before blaming the bridge. Return selected fields from PTC, not full catalogs or pixel data; results are limited to 64 KB.

If tools are missing, check that the plugin is enabled and open. Installation/update may require a new session to refresh tools. Do not search Host source, credentials or ports to bypass discovery. Host tool prefixes may vary.

`editor_capabilities`, `editor_batch`, `editor_preview`, `editor_create` and `editor_export` are legacy canvas interfaces. For PhotoCraft use `photo_call` or PTC; preview with `photo_call(method:"preview",args:{})` or `editor.preview()`, and create with `editor.create()`.

## Import a local file

Call `editor_open_file({editorId,expectedVersion,requestId,filePath})` and poll `editor_job({jobId})`. It supports PNG/JPEG/WebP/PSD/pcraft up to 32 MB, opens a new document and preserves existing artwork. Use only a user-designated attachment or a tool-returned export path. Do not put base64 file bytes in model context. Web PhotoCraft cannot read local paths using `file.openAs` or `file.placeEmbedded`; do not hunt for HTTP endpoints or credentials. Inspect the imported document and layers after completion.

## Calls and PTC

Direct calls use `photo_call({editorId,expectedVersion,requestId,method,args})` with the latest version and a new UUID. Poll `editor_job({jobId})` until complete: queued does not mean completed. Use the successful result's `appliedVersion` for the next direct call.

Scripts use `editor_run_code({editorId,expectedVersion,requestId,code})`; poll `editor_code_result({runId})`.

| Method | Purpose and return |
| --- | --- |
| `await editor.inspect()` | Current state directly, including layers; not a job wrapper |
| `await editor.commands({filter})` | Completed job; commands are in `job.result.value` |
| `await editor.create({width,height,name})` | New document; completed job |
| `await editor.execute({command,params})` | One command; completed job |
| `await editor.edit([{command,params}, …])` | Batch of commands; completed job |
| `await editor.draw({strokes,intervalMs:550})` | Real sequential strokes; 1–96 strokes, 100–600 ms intervals, individually undoable; completed strokes survive interruption |
| `await editor.preview(options)` | Preview; completed job |
| `await editor.export(options)` | Export using supported parameters; completed job |

Creation results wrap engine values; do not assume a layer ID is at `result.value.id`. Inspect after creating layers. `layer.select` takes `{layer: layerId}` or `{name: uniqueName}`, not `{id: …}`. `layer.setProps.name` renames a layer, not selects it. New drawing layers should be transparent; keep the paper background on the bottom layer.

Set `layer` explicitly on strokes when switching layers. `erase:true` or `mode:"clear"` erases pixels on that layer; it does not isolate particular strokes. With transparency locked, the engine uses background color instead. Check the layer and lock state before erasing; exposed lower-layer color does not imply all layers were erased.

Await every operation sequentially; no `Promise.all` or unawaited calls. Loops, helper functions and conditionals are available, but no Node, filesystem or network APIs. Limits: 32 KB code, 64 editor API calls, 120 seconds per script, and 65536 serialized characters per API argument object and script result. Compressing coordinates in source does not shrink decoded arguments. Check `JSON.stringify({strokes:batch,intervalMs:550}).length`, leave room and split further as needed. A 96-stroke batch may still exceed the byte limit.

`console.log/info/warn/error/debug` logs are returned by `editor_code_result`, bounded to 50 entries and 10000 characters total. Log diagnostics, not full coordinate arrays or image bytes.

For visible drawing use `editor.draw`, not an atomic `edit` containing the entire sketch. Use 500–600 ms intervals for demonstrations, usually 550 ms. Plan the displayed duration within the 120-second script budget. The optional activity overlay briefly replays submitted strokes; it is not pixel-by-pixel drawing or a system mouse moving.

After completion compare a preview with the request: structure, boundaries, occlusion and readability. Successful tools do not prove visual quality. Inspect traces and current state after failures; retain successful work and repair only the failed portion. A version conflict may follow your own previous script. Inspect before each independent script; versions are tracked within a script. Poll pending/unknown jobs rather than resubmitting. Reuse a request ID only when retrying the same request; use a new UUID for new operations.

Export with supported arguments such as `editor.export({format:"png"})`. The completed job's top-level `exportPath` is the real file location; PNG may also have `previewPath`. Do not pass `path` or `outputPath`, or search the filesystem guessing the result. If a user requests a different folder, copy the returned export through Host tools while retaining the original.

## Reference drawing and sketches

For illustrations/logos with clear color boundaries and a strong likeness requirement, use the bundled [reference contour helper](references/reference-tracing.md). Its output is already scaled to `canvasSize`, smoothed and split into strokes. Do not rescale it or rewrite contour traversal, spline interpolation or stroke splitting. For photographs or complex textures, simplify observed shapes into curves rather than tracing every color patch.

Once a contour preview is reasonable, draw a light draft in the visible editor, then add tone. Do not repeatedly render a complete sketch outside the editor before the first stroke. Complete observation, drawing, previews and necessary corrections within one user request; several bounded PTC calls are fine. Do not require the user to send “continue” for internal stages.

- Check overall proportions, curvature, occlusion and negative space first. Compare the light draft with the attachment before shading. Preserve object identity, key parts and relative placement. Simple and recognizable is better than detailed but inaccurate.
- Use smooth curves for rounded shapes, light construction lines and selective stronger contours. Avoid equally heavy outlines everywhere.
- Establish a light source and broad light/mid/dark areas. Use wide, faint strokes for volume, then limited form-following hatching. Contact shadows are darker; preserve highlights. Random marks, isolated gray patches and concentric stripes do not replace tonal structure.
- Separate outline, tone and details. Use selections or masks to contain shading; discover mask creation/editing schemas rather than guessing. Test unfamiliar brushes briefly on a temporary layer before broad shading, then remove it. Reuse already verified brushes without unnecessary tests.
- Small circular highlights/erasures need a round dab, short stroke or ellipse selection. Parallel equal-length strokes create strips or blocks regardless of brush softness.
- Inspect a reduced view for composition and enlarged focal details for intersections, erasure artifacts or misplaced shadows. If repeated edits do not help, diagnose shape, occlusion, brush or layer state instead of adding more marks. Hide guides and remove accidental overlaps before delivery.

Pressure changes width only with the corresponding dynamics enabled: use `Hard Round Pressure Size`, or `brush.shapeDynamics.enabled=true` and `brush.shapeDynamics.size.control="penPressure"`. `brush.presets.list({full:true})` returns complete settings; filter within PTC to avoid huge replies. `paint.stroke.opacity` is 0–1; fill opacity usually uses a percentage. Follow each command schema.

## Curves and minimal drawing example

Each stroke takes either `points` or an absolute-coordinate `path`: `["M",x,y]`, `["L",x,y]`, `["Q",cx,cy,x,y]`, `["C",c1x,c1y,c2x,c2y,x,y]`, `["Z"]`. The tool samples curves. Each stroke has one M; split disconnected parts. Optional stroke `pressure:0..1` provides a default; explicit point pressure (third array value or object field) wins, otherwise the engine default applies. Other properties follow `paint.stroke`.

Use Q/C for rounded contours and L for hard edges. Do not replace a whole subject with a generic circle. Split large stroke arrays within both the count and serialized-size limits.

```js
await editor.execute({command:"layer.new.layer",params:{name:"Sketch"}});
const layerId = (await editor.inspect()).document.activeLayer;
await editor.execute({command:"layer.select",params:{layer:layerId}});
await editor.draw({intervalMs:550,strokes:[{
  path:[["M",40,90],["C",70,20,150,20,180,90]],
  size:2,color:"#555555",opacity:0.65,pressure:0.7
}]});
```

Create the document first with `editor.create({width,height,name})`. This is an API example, not an artwork template. `layer.setProps` accepts `{layer:layerId,visible:true,opacity:0.8}` without a name. Wide soft shading can use `hardness:0..1`, `size` and `opacity:0..1`; do not hide structural mistakes behind random paper texture.

To constrain shading, use `select.lasso` with `{points:[[x,y],…],mode:"replace",antiAlias:true,feather:0}`. Modes include `add`, `subtract` and `intersect`; subtract highlights or occluded areas, then paint on a separate tone layer. Derive the selection from the current artwork, not fixed coordinates. Finish with `select.deselect` and `{}` so later strokes are not clipped. Before local repairs, inspect the target layer; a wide eraser can remove outline and shading together. Prefer undoing failed strokes or repairing on a separate layer, then inspect the joins.
