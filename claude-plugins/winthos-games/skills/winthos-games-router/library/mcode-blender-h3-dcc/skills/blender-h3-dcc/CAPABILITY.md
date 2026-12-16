---
name: blender-h3-dcc
description: Use for Blender white-model handoffs, mcode-dcc-inbox assets, H3 rendering, Blender extension installation, or conversational Blender blockouts. M3 analyzes and validates the video; H3 renders it while preserving the source shot structure.
---

# Blender white model to H3 final video

The white model is the final video's **spatiotemporal contract**. H3 may change appearance only. It
must not change shots, cuts, camera paths, action timing, scene layout, relative positions,
visibility, occlusion, or explicit spatial lighting relationships. Every visible source instance
must be conserved one to one: materials and designs may change, but instances must not be merged,
split, deleted, replaced, or rearranged into a new background composition.

M3 is the workflow agent. It watches the complete video, builds the Render Contract, organizes H3
generation, and performs the final multimodal review. Do not assume the subject is human; the same
contract must work for one or more people, animals, vehicles, products, architecture, pure
environments, and effects. Explicit reference routing determines whether appearance references
apply to the whole world, selected entities, the environment, materials, or lighting. Never narrow
the scope merely because one element is most prominent in a reference. Scripts handle
deterministic work such as frame count, duration, aspect ratio, structure-first prompt budgeting,
anchors, and cut candidates. They do not replace M3's visual judgment.

## M3 operating discipline

Run the following six stages in order. Do not advance while a script gate is failing.

- Never handwrite the structured H3 prompt. Use the generated `h3_prompt.txt`.
- Do not manually trim, rewrite, or re-optimize `h3_prompt.txt`. The script must fit the full
  meaning into the 6,500-character safety budget while retaining every shot, entity, and anchor
  label.
- Do not alter source-video facts, timecodes, shot counts, or hard constraints written by the
  scripts.
- Do not delete `source_inventory` entries or treat multiple `source_id` values as a disposable
  environment group.
- `M3_FILL` means the field must be completed after watching the video. Never leave it unchanged or
  guess from thumbnails.
- For reliable execution, put one visible fact in each description field, not the reasoning
  process. Use 3–8 English words for each anchor's `orientation`, `motion_state`, and
  `spatial_relations`, and do not repeat one fact across several fields.
- Visual polish cannot offset structural failure. New cuts, axis jumps, or rewritten action are
  failures.
- One attractive subject cannot offset mismatched secondary entities. Unless reference routing is
  explicitly narrower, all entities, materials, lighting, and atmosphere must belong to one world.
- Preserving the white model means preserving motion, screen position, bounds, count, occlusion,
  and timing. It never means preserving blockout materials, incomplete proxy construction, or
  viewport-placeholder appearance.
- Preserve every entity's motion contract. Continuous motion must not freeze, and static entities
  must not acquire new animation.
- References provide only permitted appearance attributes. Detect and isolate frozen poses,
  framing, layouts, unsupported held or attached elements, exaggerated deforming shapes, new
  entities, and text before final entity design. This rule applies to every subject type.
- A continuous shot still fails if its camera path is wrong. Evaluate tracking, orbiting, dolly,
  pan/tilt, target distance, azimuth, elevation, and focal-length trends separately.
- Do not call a video rendered or complete until it passes final review.
- Communicate in the user's language. Use clear English in Render Contract and appearance JSON
  description fields so the scripts can generate the H3 prompt directly.

## 1. Locate the source assets

Prefer the user-provided `mcode-dcc-inbox/<timestamp>/` folder:

- A current extension paste instruction identifies exactly one `preview_video.mp4`. Treat it as the
  only video to render. Automatically inspect the neighboring `manifest.json` as a structural
  preflight sidecar. Do not traverse or load the entire inbox, and never paste the full manifest
  JSON into the conversation or H3 prompt.
- For legacy instructions that provide only an inbox path, parse the manifest's `files` entries to
  identify the corresponding `preview_video*.mp4`. Do not read `instruction.txt` or load every file
  in the folder as model input.
- Manifest v3 from the current extension contains `structure_evidence`. Blender assigns a stable
  `source_id` to every renderable source object and samples its screen-space bounds, world position
  and size, camera pose, focal length, and shift. Prefer this evidence while still checking
  occlusion and semantics against the video.
- If the supplied folder is stale, inspect the newest folder under `~/mcode-dcc-inbox/` and verify
  its manifest.
- If no usable export exists, ask the user to send the white model from Blender first.

Processing an existing export does not require launching Blender. Before installing the extension,
exporting again, or building a Blender blockout in the background, read
[Blender operations](references/blender-operations.md) and complete its installation checks.

## 2. Preflight and Render Contract

Create a separate work directory for each video, then run:

```bash
python3 "<skill-directory>/scripts/m3_render_workflow.py" preflight \
  --source "<preview_video.mp4>" \
  --manifest "<manifest.json>" \
  --workdir "<work-directory>"
```

The script creates `preflight.json`, `render_contract.json`, `appearance.json`, and
`source_anchor_frames/`. M3 must watch the complete source video before filling the contract from
the anchor frames.

Complete `render_contract.json` as follows:

- Set `watched_full_source` to `true`.
- Complete `source_inventory` first. With Blender `structure_evidence`, the script already lists
  every sampled visible source object by stable `source_id`; verify name, type, first and last
  visible time, and `identity_cues` without deleting entries. When a legacy manifest contains only
  the `V001` placeholder, derive the `V001...Vnnn` visible-instance inventory from the full video
  and anchors. Every independent seat, block, support, foreground occluder, or repeated instance
  needs its own `source_id`.
- `entities` are semantic and style groups, not a way to remove source instances. Every entity's
  `source_instance_ids` must list its exact members, `instance_count` must match, and
  `conservation_rule` must remain `one_to_one_no_merge_split_delete_or_replace`. Repeated instances
  may share an entity style, but H3 must preserve each one separately. Assign every inventory ID
  exactly once.
- Fill each entity's `entity_class`, `importance`, source-video role, structural constraints, and
  `motion_contract`. `motion_contract.mode` must be one of `locomotion`, `rigid_travel`,
  `articulation`, `manipulation`, `deformation`, `effect_evolution`, `static`, or `camera_only`.
  `static` is a hard constraint: the entity must not be animated.
- Fill `camera_contract` for every shot. Record camera-motion type, tracked subject, world path,
  target-distance trend, azimuth trend, elevation trend, focal-length trend, screen-composition
  rules, and forbidden substitutions separately. `motion_type` must be one of `static`, `tracking`,
  `dolly`, `orbit`, `pan_tilt`, `crane`, `handheld`, or `compound`. Do not mistake subject movement
  for a camera push, or tracking for an orbit or centered frontal dolly.
- Record holding, contact, support, attachment, carrying, and interleaved occlusion relationships
  in `interaction_contracts`. Keep an empty array when there are none. This prevents H3 from adding
  grips or ground contacts and from changing attachments.
- Complete every anchor. `composition` records shot scale, visual balance, and depth.
  `tracked_instances` must contain every `source_id` at every anchor. For each item, fill visibility,
  center X/Y, bounding-box width/height percentages, semantic orientation, current motion state, and
  relations to other entities or screen landmarks. Estimate percentages over the full frame with
  top-left as 0 and bottom-right as 100. For an `offscreen` entity, set all four measurements to
  `null` and state which side it exited in the relation field.
- When Blender evidence already supplies bounds, M3 only needs to verify them and correct occlusion
  state. In video-only mode, M3 estimates them. Keep an `offscreen` record even when an instance is
  currently outside the frame so it is not forgotten when it returns.
- `shot_scale` must be one of `extreme_wide`, `wide`, `full`, `medium_full`, `medium`, `close`, or
  `extreme_close`. Use a short orientation phrase appropriate to the entity, such as a creature's
  viewing direction, vehicle nose direction, product front, or effect expansion direction. Do not
  force nonhuman entities into human orientation labels.
- Keep `shot_count: 1` for a single continuous shot. Do not add shots merely because the frame
  content changes.
- When cut candidates exist, inspect frames before and after each candidate before deciding whether
  it is a real cut.

Before submission, check eight domains: shots and cuts; camera extrinsic path; camera intrinsics and
focal length; source-instance count and identity; per-entity motion; contact and attachment;
depth, occlusion, and entry/exit; and spatial lighting logic. A domain that says only "preserve the
source" without a testable fact is incomplete.

Then run:

```bash
python3 "<skill-directory>/scripts/m3_render_workflow.py" check-contract \
  --contract "<work-directory>/render_contract.json"
```

Fix the JSON when validation fails. Never bypass the check.

## 3. Build the full-scene appearance contract

If the user has not specified an appearance, ask once:

> How would you like this white model rendered?
> - One-click render (recommended): M3 chooses a stable style from the design, action, and camera.
> - Custom render: describe the final look in one sentence or provide a visual reference.

Complete `appearance.json`. Start with a `style_source_summary` that contains visual language only,
not a reference pose, composition, or object relationship. Add one `reference_routes` entry for
each reference input. Keep the array empty when there is no appearance reference.

### Reference structural-dominance gate

Before submission, classify each reference's purpose and structural-dominance risk. A prompt that
merely says not to inherit pose is not sufficient.

1. Determine purpose. Use `identity_and_style` when the user needs exact identity, complete design,
   or equipment. Use `style_only` for visual style, color, material, detail density, or lighting.
   Default to `style_only` when unclear.
2. Mark high risk for any complete grounded or locked pose; complete object showcase; centered
   static framing that conflicts with source motion or shot scale; large held, attached, dragged,
   or occluding silhouettes unsupported by the source; dominant background perspective or layout;
   a reference where target style/material evidence is too small; or a main view that conflicts with
   the source's main view. Apply the same test to people, animals, vehicles, products, architecture,
   and environments.
3. For high-risk `style_only` references, prefer a **non-destructive style crop copy**. Keep regions
   that express identity cues, palette, material, surface detail, and lighting. Exclude complete
   grounded poses, stages or horizons, unsupported attachment silhouettes, and dominant background
   layout. Never stretch or overwrite the original, and visually confirm the crop remains clear.
4. Submit only the selected crop, not both crop and original; otherwise the original reintroduces
   the excluded composition. If a safe crop is not possible, retain the original, disclose the
   structural risk, and do not silently remove identity information requested by the user.
5. Do not silently crop required complete designs from `identity_and_style` references. Keep the
   original, record every risk, and explain that identity/equipment fidelity may compete with
   action/camera fidelity. If structure is the priority, recommend closer, multi-view, or
   action-compatible references.
6. When the cause may be aspect ratio rather than composition, do not conclude from one random
   generation. Hold source, prompt, parameters, and seed constant, compare original and crop, and
   generate twice per option when practical. Change defaults only when a difference repeats in the
   same direction.

- `reference_routes.scope` must be `global_world`, `entity_set`, `environment_only`,
  `materials_only`, or `lighting_only`. `entity_set` and `environment_only` must list actual entity
  labels in `target_entities`; other scopes may leave it empty to mean global.
- A prominent person or object does not make the reference entity-only. Use `global_world` when the
  user asks for the whole image to follow the reference, and narrow routing only when the user
  explicitly limits the target or attribute.
- Put 1–6 short appearance attributes in `safe_style_attributes`, such as era, form language,
  palette, material, detail density, or lighting. Do not include pose, camera, layout, motion, or new
  objects. The script preserves all of these short entries without truncating the array.
- Complete `reference_structure_review` for every reference. `risk_flags` may contain only
  `explicit_pose`, `camera_or_framing`, `environment_layout`, `held_or_attached_elements`,
  `large_deforming_or_occluding_elements`, `source_unsupported_entities`, or `text_or_branding`.
  Put concrete risks in `blocked_reference_details` and keep `mitigation_applied: true`. A complete
  display pose is `explicit_pose`, subject-size or shot-scale conflict is `camera_or_framing`, and
  dominant background perspective is `environment_layout`. Resolve original-versus-crop selection
  before submitting a high-risk reference. Both arrays may be empty when there is no risk.
- Keep `structure_transfer_policy` as
  `appearance_only_no_pose_framing_motion_layout_or_new_elements`. The script also writes the full,
  non-compressible exclusion set: pose, body configuration, camera, framing, motion, timing, layout,
  count, bounding boxes, visibility, occlusion, and source-unsupported elements. The source
  spatiotemporal contract always wins over a conflicting reference.
- Complete every part of `global_style_bible`: era, visual language, palette, material language,
  environment design, prop design, lighting, and atmosphere. Put one visible design fact in each
  field without restating spatiotemporal structure.
- `entity_appearances` keys must match every entity label in the contract exactly. Complete
  `semantic_target`, `final_materials_and_detail`, and `style_route`, and retain the script-provided
  `source_visual_policy`, `silhouette_policy`, and `source_unsupported_additions`. Every entity needs
  an explicit finished design. `final_materials_and_detail` must cover material, construction, edge
  treatment, and surface-light response.
- Keep each entity's `source_visual_policy` as `spatiotemporal_evidence_only`. The white model
  supplies motion, size, silhouette, position, count, visibility, occlusion, and timing evidence,
  but its placeholder appearance is not the final design.
- Keep `silhouette_policy` as `stay_within_source_bounds_and_articulation_envelope`, and keep
  `source_unsupported_additions` empty. Unsupported held, attached, draped, textual, or background
  elements belong in blocked reference details, never in `semantic_target` or
  `final_materials_and_detail`.
- Do not change `blockout_rejection`. Even uncertain proxy geometry must receive a World Style
  design within its source bounds. Reject blockout materials, default viewport appearance,
  incomplete proxy construction, and undesigned placeholders.
- Use `sound` for the audio direction.
- Set `watched_references` to `true` after reviewing appearance inputs. Also set it to `true` when
  there are no references, meaning that no input needs to be read.

For `global_world`, extract era, form language, material, palette, detail density, and atmosphere
and apply them to every entity while preserving source count, position, scale, visibility timing,
and occlusion. A reference must not overwrite source spatiotemporal structure. Do not add entities,
brands, dialogue, or readable text unless requested.

## 4. Build the H3 prompt and submit

Prepare the technical H3 reference according to `preflight.json.timeline_plan`:

```bash
python3 "<skill-directory>/scripts/h3_timeline_contract.py" prepare-reference \
  --source "<preview_video.mp4>" \
  --output "<work-directory>/h3_reference.mp4" \
  --num-frames <timeline_plan.num_frames>
```

If `strict_single_pass_recommended` is `false`, do not submit directly. Read
[Segmented continuation](references/segmented-continuation.md).

Build the fixed prompt:

```bash
python3 "<skill-directory>/scripts/m3_render_workflow.py" build-prompt \
  --contract "<work-directory>/render_contract.json" \
  --appearance "<work-directory>/appearance.json" \
  --output "<work-directory>/h3_prompt.txt"
```

The script also creates `h3_prompt_budget.json`. Confirm all of the following:

- `within_budget` is `true`.
- `protected_content_valid` and `ready_to_submit` are both `true`.
- `prompt_characters` is no more than 6,500, safely below the 7,000-character limit of MiniMax's
  public H3/CLI submission channels. Do not describe this as H3's underlying context limit.
- `protected_content` contains every shot label, entity conservation item, anchor timecode, and
  structure/style block.
- The prompt includes `[INSTANCE REGISTRY]`, `[ENTITY CONSERVATION]`, `[INTERACTIONS]`,
  `[STATIC LOCK]` when needed, and every `source_id`. Do not submit if any source ID is absent.
- Every reference route contains complete `safe=`, `risks=`, `block=`, `policy=`, and `exclude=`
  sections without ellipses. Do not submit if a safe attribute or blocked detail is missing.

The script uses a scalable compact structure rather than repetitive prose. `[INSTANCE REGISTRY]`
maps all source IDs once, contiguous instances use ranges, static entities share a `[STATIC LOCK]`,
and anchors encode per-instance visibility, bounds, and motion state with `V/P/O/D`. The result still
protects every source ID, one-to-one count, per-anchor visibility/position/bounds, primary and dynamic
orientation and motion, dynamic motion locks, complete static locks, camera decomposition,
interactions, reference routes, semantic/material mapping, and blockout rejection. Even when the
raw contract exceeds 10,000 characters, M3 must not take the first 6,991 characters, remove later
anchors, or summarize it. Stop when budget validation fails.

Load the `write-h3-prompts` skill from the `video-creater` plugin and submit with these fixed
parameters:

- Model: `MiniMax-H3`.
- Task: Ref2VA `video editing`, not loose reference generation.
- `reference_video_paths`: `h3_reference.mp4`.
- Only user-supplied appearance references go in `reference_image_paths`, and their scope must match
  `reference_routes`. Submit only the original or crop selected by the structural-dominance gate,
  never both. For `global_world`, do not extract only the most prominent entity's appearance.
- Prompt: use the budget-approved `h3_prompt.txt` unchanged. Do not let another prompt optimizer
  add, remove, summarize, or trim content.
- Duration: use `preflight.json.timeline_plan.generation_duration`.
- Generate at base resolution first. Allow 2K Regenerate only after structure passes.
- Submit once after the user confirms the paid generation.

For a single shot within interface limits, generate the full shot in one pass. Do not pre-split it
into 2–3 second clips or substitute start/end frames for the reference video.

## 5. Technical conform and QA package

After H3 returns, conform it to the source timeline and aspect ratio:

```bash
python3 "<skill-directory>/scripts/h3_timeline_contract.py" conform-result \
  --source "<preview_video.mp4>" --result "<raw-H3-result>" \
  --output "<work-directory>/conformed_result.mp4"
```

Then build the M3 review package:

```bash
python3 "<skill-directory>/scripts/m3_render_workflow.py" prepare-qa \
  --source "<preview_video.mp4>" \
  --result "<work-directory>/conformed_result.mp4" \
  --contract "<work-directory>/render_contract.json" \
  --appearance "<work-directory>/appearance.json" \
  --workdir "<work-directory>"
```

The script creates `qa_review.json`, `qa_frames/`, and 9–21 evenly spaced action-comparison pairs in
`qa_motion_frames/`. M3 must:

1. Watch the complete white model and conformed result.
2. Review every paired anchor frame, every `motion_frame_pairs` entry, and every new-cut candidate.
   Camera parallax in the background is not subject motion. Evaluate subject root displacement,
   articulation/deformation phase, and contact timing separately.
3. Audit every `source_inventory` item instead of judging broad semantic groups. Set each
   `source_instance_reviews.status` to `preserved`, `missing`, `merged`, `split`, or `replaced` and
   provide timecode evidence. Any status other than `preserved` automatically causes
   `structure_failed`.
4. Fill every numeric `primary_screen_space_reviews.observed` value with timecode evidence. The
   script computes center and bounding-box error for primary instances; prose cannot replace the
   arithmetic. For each visible instance, center error must be at most 8 percentage points and
   width/height error at most 10. Visibility, orientation, and spatial relations must match. If
   several source instances become one new object, set `source_instance_conservation: false`. If a
   foreground occluder is absent when required, set
   `source_instance_visibility_and_occlusion: false`.
5. Compare `camera_contract_targets` and review motion type, tracking target, world path, target
   distance, azimuth, elevation, focal length, and composition center separately. No cuts does not
   mean pass. Mark `camera_motion_decomposition: false` when tracking becomes a dolly, orbit,
   reverse angle, or centered showcase.
6. Compare `entity_motion_targets` for every entity's mode, direction, speed changes, continuity,
   and forbidden substitutions. For every non-`static`/non-`camera_only` entity, complete
   `entity_motion_reviews`: status, root displacement, action/deformation phase, contact timing,
   and timecode evidence. Status must be `preserved`, `frozen`, `slowed`, `wrong_direction`,
   `wrong_phase`, or `replaced`. Judge each of the three booleans independently. Frozen moving
   entities, animated static entities, or merged/swapped entity motion set
   `entity_motion_contracts: false`.
7. Compare `interaction_targets` for holding, contact, support, attachment, carrying, and interleaved
   occlusion. New contact or attachment absent from the source sets
   `interaction_and_contact_relations: false`.
8. Compare every entity with `style_target` and its `style_route`. Any source blockout material,
   default viewport material, incomplete proxy construction, undesigned placeholder, or source
   instance that disappears when it should remain sets `source_instance_render_completion: false`.
9. Fill every QA check's `pass` value and concrete timecode evidence. Set
   `watched_full_result`, `reviewed_style_target`, `reviewed_all_comparison_frames`,
   `reviewed_all_motion_frames`, and `reviewed_every_source_instance` to `true`.
10. Use `verdict: structure_failed` for structural failure, `verdict: style_failed` when structure
    passes but style fails, and `verdict: pass` only when both pass.

Finally run:

```bash
python3 "<skill-directory>/scripts/m3_render_workflow.py" finalize-qa \
  --qa "<work-directory>/qa_review.json"
```

The script blocks a pass when technical preflight failed, review fields are incomplete, the full
videos or style contract were not reviewed, or either structure or style failed. A missing, merged,
split, or replaced source ID; a frozen dynamic entity; a motion-field mismatch; or computed primary
screen-space error above tolerance forces structural failure even if M3 marked broad checks true.

## 6. Delivery and stopping conditions

For a pass, provide a short review summary covering duration/aspect ratio, shots/cuts, camera,
per-entity motion, scene objects, occlusion, spatial lighting relationships, environment/prop style,
and whole-scene visual consistency.

For a failure, list the timecode, object, and mismatch without automatically spending again:

- Call structural failure "structure preservation failed" and style failure "full-scene style
  failed", with separate timecodes, objects, and differences.
- On the first failure, show the cause and correction. Recommend segmented continuation only for
  camera-continuity failure. For style-only failure, retain the full reference video and strengthen
  the global style contract.
- On the second failure, stop spending and state that H3 cannot reliably satisfy this shot contract.
- Never present a selected excerpt, hidden cut, or attractive frame as proof of success.

H3 is not a pixel-for-pixel renderer. This skill provides stable orchestration and rejects invalid
deliveries; it cannot guarantee that every generation will pass a continuous-shot review.
