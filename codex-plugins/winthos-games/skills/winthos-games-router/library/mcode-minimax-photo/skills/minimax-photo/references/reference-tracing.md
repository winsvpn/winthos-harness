# Reference contours as drawing strokes

Use for illustrations or logos with clear boundaries. Inspect the attachment first for object identity, key parts and occlusion. This helper finds color/mask boundaries; it does not understand objects or guarantee likeness.

## Run

The script is `scripts/trace_reference.py` relative to this Skill. It needs Python 3 and Pillow. If unavailable, use manually planned curves instead of starting a dependency installation. A reference's local file may be a tool input, but never replace the user's actual chat image attachment with a path.

```sh
python3 <skill-directory>/scripts/trace_reference.py <reference-image> --color '#4080c0' --tolerance 70 --width 1000 --preview outline-check.png > strokes.json
```

Choose the color from the current reference; the example color is not a subject template. Extract distinct colors separately when needed, or supply a white-foreground/black-background mask and omit `--color`. Do not extract every small color patch from a photograph.

Output contains `canvasSize` (aspect ratio preserved), `regions`, `contours` and `strokes`. Each stroke has `{points:[[x,y],…]}`. A contour's zero-based `firstStroke` and `strokeCount` identify its consecutive strokes; `bounds:[left,top,right,bottom]` and `signedArea` identify bounds and orientation (positive outer boundary, negative hole). To construct a closed selection, concatenate that range's points, skipping duplicate shared endpoints. Do not guess groups by distance or trace them again.

The optional preview is a white-background outline image, at most 1024 pixels on its longest side; its path must be new and cannot overwrite an existing file. Inspect it once for background selection, missing subjects and unwanted inner edges. Adjust color tolerance or the mask if necessary. Read/filter the formatted JSON using a script rather than dumping all coordinates into context. Normal use does not require reading or rewriting the helper.

`--min-area 12` ignores fragments; `--smooth 1` smooths contours (use 0 for hard corners); `--epsilon 0.6` simplifies points; `--stroke-length 100` limits each stroke's length. Analysis is bounded to 640×640 pixels, 64 regions and 512 strokes. Limits fail explicitly; do not repeat the same failing parameters.

## Use the returned coordinates directly

`sourceSize` and `analysisSize` describe provenance only. `strokes[].points` and `contours[].bounds` already use `canvasSize` pixels with the origin at the top left. Create the document at `canvasSize` and draw directly. Do not multiply by the source-to-canvas ratio again. Only apply one further uniform transform if the user requests a different size or placement.

The helper already smooths, simplifies and splits by cumulative path length; adjacent strokes share endpoints. Control this with `--smooth` and `--stroke-length`, not another Catmull–Rom implementation or resampling pass. Hand-added curves can use `editor.draw` Q/C paths, which the editor samples.

After checking outline completeness and occlusion, draw a light draft first. For a simple sketch, add a few broad faint tones and key details. Do not render an entire finished study outside the editor before drawing. Color boundaries do not identify objects; compare the reference before adding details.

## Draw in the editor

Create at `canvasSize`; use separate outline, tone and detail layers. Add `layer`, `size`, `color`, `opacity` and `pressure` to each stroke, then call `editor.draw`. Embed the relevant path data into PTC: PTC has no filesystem API. Keep code below 32 KB, each draw at 96 strokes or fewer and each script under 120 seconds; also respect the serialized-argument limit. Use 550 ms stroke intervals for demonstrations.

Start light and selectively strengthen contours. Derive details and occlusion from the reference. Color segmentation cannot determine pencil shading: use separate tone layers, selections, broad faint brushwork and restrained hatching while preserving highlights. Fix only clear shape, occlusion and spill problems after comparing previews. Do not import the helper preview as a substitute for requested visible drawing.
