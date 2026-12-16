# Segmented continuation

Use this only when a single shot exceeds the interface limit, or when a strict single-pass attempt
fails and the user approves one final retry.

## Fixed rules

- Use 4–6 second segments with 0.5–1 second overlap. Expand the window if the interface has a longer
  minimum duration.
- Each segment must use the corresponding white-model slice as its video-editing input and reuse the
  same appearance references.
- Give the next segment the previous result's final 0.5–1 second as an additional reference to
  preserve motion speed and visual continuity.
- Use the previous segment's last frame as a hard boundary only when the tool explicitly supports
  combined Ref2VA and FL2VA. Otherwise use video-based soft continuation and do not claim a hard
  lock.
- Place seams in occlusion, low-texture, low-motion, or fast-pan regions. Avoid action impacts,
  direction reversals, facial close-ups, and high-parallax orbits.
- Use the overlap only to select a continuous seam. Do not hide failure with dissolves, hard cuts,
  or new shots.

Run preflight, contract, prompt, and QA independently for every segment. After assembly, run
`prepare-qa` with the complete original white model as the source and review the result as one
continuous shot. Any perceptible seam is a structural failure.
