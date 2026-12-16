# Generate with visual references

Upload the selected original images in prompt order, within the limits in
[model-spec.md](model-spec.md). Keep each reference separate and intact.

Refer to each image as Picture 1, Picture 2, and so on, in `reference_images` order.
Point to what each picture supplies. Use the [prompt rules](../CAPABILITY.md#prepare-the-prompt)
for details of the new scene that the references leave open.

Put the selected base image first when there is one. Keep the other inputs in the user's order,
then append selected search references. Update picture numbers whenever the input order changes.
Follow the [prompt preparation rules](../CAPABILITY.md#prepare-the-prompt) for when to inspect a reference.

## Say what to take from each picture

A reference can supply subjects, scene, layout, typography, pose, camera, style, palette, light,
material, or structure. One picture can supply several aspects. State only what to use from each reference image. Do not describe its contents.

State the new composition the user asks for and which parts of each source contribute to it. Keep the roles and labels consistent throughout the prompt. Include counts when specified. When a source should change form, name the target form, such as a clean printed form.

## Examples

**Wallpaper using a character reference.** The user wants a full-body phone wallpaper of the
character in Picture 1 on a neon street at night.

> Make a phone wallpaper showing the character from Picture 1 full length on a neon street at night.

**Apply artwork to an existing product.** Use the tote in Picture 1 as the base and the artwork in
Picture 2 as the print on its front panel.

**People from several pictures in another picture's scene.** The user wants the three friends in
Pictures 1–3, from left to right, at the café in Picture 4.

> Place the three friends from Pictures 1, 2, and 3, in that order from left to right, at the café
> in Picture 4.

**Layout from one picture, subject from another.** The user wants a poster for the perfume in
Picture 2 in the layout of Picture 1.

> Make a poster for the perfume in Picture 2 using the layout of Picture 1.

**Framing from one picture, people from others.** The user wants a group shot arranged like
Picture 5, with the people from Pictures 1–4, all in the same navy work uniform.

> Arrange the people from Pictures 1–4 from left to right as in Picture 5, all wearing the same
> navy work uniform.

**Style from one picture, new content.** The user wants a lighthouse keeper feeding seagulls on a
stormy evening, in the style of Picture 1.

> Draw a lighthouse keeper feeding seagulls on a stormy evening in the style of Picture 1.

**Light from one picture, applied to another.** The user wants Picture 1 relit to match Picture 2.

> Relight Picture 1 to match Picture 2.

**A sketch for the layout, character sheets for the looks.** The user wants a hand-drawn storyboard
finished with two characters.

> Turn the hand-drawn storyboard in Picture 1 into finished 3D panels, following its panel layout,
> camera angles, and actions. The swordsman in the long robe is the character in Picture 2, and the
> one in the cloak is the character in Picture 3.

**Features from many pictures in one design.** The user wants a new creature that mixes features.

> Design one new creature that combines the ears from Picture 1, the horns from Picture 2, the wing
> shape from Picture 3, and the fur pattern from Picture 4, on a plain studio background.
