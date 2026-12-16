# Edit an existing image

Use the image model for every edit, including corrections. Send the user's selected base image
and follow the [prompt preparation rules](../CAPABILITY.md#prepare-the-prompt) for the edit instruction.

## Write only the requested edit

Do not expand an edit request. Identify the target with the shortest clear reference. State
each requested change and explicit constraint once. The model sees the source image. Every extra
visual detail is another instruction to draw something and can make the result less faithful.

- Do not describe the source scene. If the user asks to preserve a feature, name it and refer
  to the source. Never turn a preservation request into a list of visible details.
- Do not expand a style, mood, or quality term into visual traits or techniques. The user's term
  is sufficient. Leave the execution to the image model.
- Do not prescribe how to carry out an edit or repair its surroundings unless the user specified
  how. When correcting a previous result, identify the missed change and its target. The earlier
  mistake does not justify adding new visual constraints.

Before submission, check the actual prompt phrase by phrase. Keep a visual detail only if
the user requested it or it is necessary to identify the target or reference. Delete everything
added solely to prevent a possible mistake, even when it accurately describes the source image.

For a precise change, include the value or wording the user supplied. For a revision, apply the
correction to the selected version. For annotations, point the model to the marked edit and ask
for the finished artwork. Inspect the source only when the target is ambiguous. For lettering,
follow [text.md](text.md).

When the user requests pixel-level consistency or preservation, include that requirement once in
the prompt and send the edit to the image model. Never use OpenCV, image editors, compositing, or
custom repair scripts to meet that requirement. Use the
[delivery rules](delivery.md#complete-successful-results) to deliver the model's result directly.

## Review on request

When the user asks for a review, compare the source and result once. Include visible changes to
named areas outside the target and unintended white-balance shifts.

## Examples

User request: The colors look too gray. Make it feel more ethereal.

Correct example: Make the colors in Picture 1 more vivid and the mood more ethereal.

Incorrect example: Make the colors in Picture 1 more vivid and the mood more ethereal with violet mist and gold rim lighting.

---

User request: Put the lamp from the second picture on the nightstand in the first.

Correct example: Place the lamp from Picture 2 on the nightstand in Picture 1.

Incorrect example: Place the lamp from Picture 2 on the nightstand in Picture 1, matching its brass finish and pleated shade.

---

User request: Add a reading lamp to the nightstand in this photo.

Correct example: Add a reading lamp to the nightstand in Picture 1.

Incorrect example: Add a reading lamp with an adjustable arm to the nightstand in Picture 1.

---

User request: Remove the cup from the table and leave everything else as it is.

Correct example: Remove the cup from the table in Picture 1. Keep the rest of the image unchanged.

Incorrect example: Remove the cup from the table in Picture 1. Fill the spot with oak grain and warm reflections. Keep the rest of the image unchanged.

---

User request: The body of the cup is still too shiny. Make it matte and keep the handle as it is.

Correct example: Make the body of the cup in Picture 1 matte. Keep the handle as shown.

Incorrect example: Make the body of the cup in Picture 1 matte. Keep the handle as shown, including its oval opening, curved sides, and glossy finish.
