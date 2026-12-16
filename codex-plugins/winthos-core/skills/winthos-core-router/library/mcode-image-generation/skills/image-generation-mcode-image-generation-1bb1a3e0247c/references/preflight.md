# Check the image request

Inspect the current tool:

```bash
mcode-tools connector tool connector__matrix__generate_image
```

Use [model-spec.md](model-spec.md) for the generation parameters and defaults. Inspect the tool's
`input_schema` and `output_schema` for the invocation and result structure. If discovery fails,
explain the blocker before submission.

Check that every picture number matches an actual entry in `reference_images`, every supplied
image has a stated role, and any reference search was requested or approved by the user.
Update numbering whenever the input list changes.

Read each final `requests[].prompt` before submitting it. Write the instructions in English
and use only `Picture 1`, `Picture 2`, and so on for numbered references. Keep names,
identifiers, numbers, and requested on-image copy as supplied.

Do not describe the contents of the input images in the prompt. Use short references to identify
what the user wants to change, use, or preserve. Remove lists of unchanged details, transcriptions
of unchanged text, and negative prompts. For edits, remove visual details added solely as a
precaution. Retain the user's explicit constraints and remove design choices they did
not specify or delegate.

Check each reference file against the limits in the model specification before upload. When a file
is outside them, tell the user and ask for a supported file; do not convert, resize, or crop it with
code. Resolve missing inputs and invalid parameters, then proceed to [delivery.md](delivery.md).
