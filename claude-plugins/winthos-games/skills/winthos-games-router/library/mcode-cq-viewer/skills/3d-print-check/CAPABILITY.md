---
name: 3d-print-check
description: >-
  Use this skill when a user wants a model checked for FDM 3D-printability, including overhangs,
  bed contact, thin walls, orientation, support risk, or multi-view inspection. Use the cq-viewer
  MCP tools instead of guessing from a screenshot.
---

# 3D Print Check

This Skill is for pre-flight FDM print checks and does not replace the slicer’s final G-code preview. Input may be STL, STEP, or STP; confirm the model path first, then use the cq-viewer MCP tools for a reproducible numerical report.

## Standard workflow

1. Use list_model_folders to find the model; if needed, use add_model_file to open it in 3D Design. Do not execute Python or shell scripts supplied by the user.
2. Run analyze_printability for the first pass. Defaults are a 45° overhang threshold, 0.2 mm bed tolerance, 1.2 mm minimum wall thickness, and an 8×8 vertical ray grid. If the user gives a printer, material, or nozzle, adjust max_overhang_deg, min_wall_mm, and ray_grid accordingly.
3. Interpret the report as follows:
   - overhang：area and triangle count, identifying regions that may need supports or a different orientation；
   - bed_contact：candidate bed-contact faces and the bottom position, noting that the model may be floating；
   - wall_thickness：thickness samples from paired vertical-ray intersections；this is not a complete proof for every surface normal; call out open faces, non-manifold geometry, and internal voids；
   - warnings：turn each warning into an actionable recommendation; do not describe “no threshold risks found” as a guarantee of printability。
4. Use render_model_views for multi-view white-model/product renders covering at least iso, front, right, top, and bottom. If no screenshots are available, say that a 3D Design page or reference images are needed.
5. For parametric surfaces, use build_parametric_surface or inspect_a_surface: OCP returns analytic normals and curvature; use set_surface_diagnostic to switch the current page to zebra, studio, or curvature. Zebra, reflection lines, and curvature samples are diagnostic aids, not Class-A/G2 certification and do not prove the absence of self-intersections.
6. Summarize model size, print orientation, overhang area/ratio, bed contact, minimum/mean wall thickness and sample count, risk level, recommended orientation/support strategy, and items that still need confirmation in the slicer.

## Tool conventions

- analyze_printability reads model files and returns a structured millimetre report plus overhang/bed-contact visual labels. Labels support diagnostic shaders or later UI; they are not per-face engineering certification.
- render_model_views accepts captured view screenshots and creates background jobs by view; do not fabricate or stitch geometry to make it “look better”.
- list_render_jobs reads background jobs; rendering needs background Agent permission, and the user must handle approval cards.
- build_parametric_surface generates a new open B-spline surface and exports a real STEP without editing imported STEP files.
- set_surface_diagnostic changes only the diagnostic display of an open 3D Design page; without a page connection, the result states whether the request was queued or could not run immediately.

## Report boundaries

- Results depend on the model mesh, sampling density, print orientation, material, nozzle, and slicer settings.
- Ray wall-thickness checks use the build Z direction by default; they do not replace normal-direction or global voxelized wall-thickness analysis.
- STEP is converted to a bounded-resolution triangle mesh before checking; return to the source CAD application when exact CAD semantics are needed.
- An open surface should not be treated as directly printable solid geometry; sew, thicken, or repair it in CAD/the slicer first.
