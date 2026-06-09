---
name: action-sprite-atlas
description: Generate a single-action character spritesheet from one reference image, an action description or built-in mode, and a requested frame layout. Use this skill whenever the user wants a reference image turned into an animated sprite atlas, action frames, game sprite strip, n-frame motion sheet, 192x208 cell spritesheet, focus mode, music/rhythm mode, or merit/wooden-fish mode, even if they do not say "atlas" explicitly. Defaults to a transparent-background atlas with 192x208 cells, grounded by the reference image and generated through $imagegen.
---

# Action Sprite Atlas

## Overview

Create a single-action sprite atlas from:

- one character reference image
- one action description or built-in action mode
- a frame count and layout

Default geometry is `n` columns, 1 row, `192x208` pixels per cell. If the user requests a layout such as `1x4` or `2x4`, treat it as rows by columns. The final target size is `(cols * 192) x (rows * 208)`.

This skill is based on the visual discipline of `hatch-pet`, but it is not a Codex pet packaging workflow. It creates one action strip, not an 8x9 pet atlas, and it does not create `pet.json`.

## Inputs

Require these inputs before generation:

- `reference`: absolute path to one uploaded/reference image
- `action`: a short custom action description, such as "swinging a sword", "jumping and landing", or "waving with the left hand"; not required if the user chooses a built-in mode
- `frames`: positive integer frame count
- `rows` and `cols`: optional atlas layout; default `rows=1`, `cols=frames`

If the user omits the reference image or frame count, ask for only the missing value. Ask for an action only when the user did not provide a custom action and did not choose a built-in mode. If the user gives a relative image path, resolve it against the current workspace when possible and tell the user which absolute path is being used.

Optional inputs:

- `name`: character or output name
- `cell_width`: default `192`
- `cell_height`: default `208`
- `mode`: optional built-in action mode: `focus`, `rhythm`, or `merit`
- `style_notes`: extra style constraints
- `output_dir`: run folder

## Built-In Modes

When the user asks for one of these modes, expand it into the exact action spec below. The user may still override frame count, layout, background, or extra style details.

Built-in mode output defaults:

- transparent background by default
- use chroma green only when the user explicitly asks for green-screen/绿底 output
- final files may be named with the mode label, for example `name&&专注模式.png`, `name&&音乐律动.png`, or `name&&功德模式.png`
- when the user asks for all three modes for one reference, generate three separate atlases rather than combining them into one sheet

### Focus Mode

Triggers: `专注模式`, `focus mode`, `work mode`, `working`.

Defaults:

- `frames=4`, `rows=1`, `cols=4`
- character has a laptop on the lap or directly in front of the body
- serious working/typing posture
- subtle body, paw/hand, head, or ear movement across frames
- at least one frame includes a blink
- laptop remains visible, stable, and aligned to the character in every frame

### Music Rhythm Mode

Triggers: `音乐律动`, `律动模式`, `rhythm mode`, `dance`, `singing`, `beat`.

Defaults:

- `frames=8`, `rows=2`, `cols=4`
- one coherent loop in reading order: left to right across the first row, then left to right across the second row
- choose one rhythm idea that fits the reference character: dancing, singing, clapping, tapping the beat, swaying, or a character-specific meme/action if the identity clearly suggests one
- if no strong character association exists, use a simple bounce/sway/clap loop
- keep motion continuous; avoid unrelated random poses between frames
- include a blink or small expressive beat if it does not break continuity

### Merit Mode

Triggers: `功德模式`, `木鱼`, `merit mode`, `wooden fish`, `mokugyo`.

Defaults:

- `frames=4`, `rows=1`, `cols=4`
- character sits low/cross-legged when anatomy allows; otherwise use the closest stable seated pose
- a wooden fish is fixed directly in front of the character in every frame
- the same hand, paw, claw, or limb holds the mallet in every frame
- frame plan: raised mallet, descending mallet, strike frame, recovery/blink
- in the strike frame, the mallet head must visibly touch the top of the wooden fish at the strike point; do not accept floating, offset, missed, switched-hand, or cushion/table hits
- include a blink in one frame, usually recovery

## Custom Actions

If the user describes a different action, follow the custom action exactly. Infer only the frame plan and layout details needed to make the atlas readable. Do not replace a custom action with a built-in mode unless the user clearly named that mode.

## Generation Delegation

Use `$imagegen` for all normal visual generation.

Before generating the atlas, load and follow:

```text
${CODEX_HOME:-$HOME/.codex}/skills/.system/imagegen/SKILL.md
```

Do not call the Image API directly for the normal path. Let `$imagegen` choose its built-in-first path and fallback behavior.

Pass the prepared prompt as the authoritative visual spec. Keep the prompt sprite-specific and terse. For built-in modes, include the relevant mode defaults and critical QA language. Do not add hero-art, poster, painterly, product, 3D, or marketing-style embellishment.

Hard boundary: do not create, draw, tile, warp, or synthesize character frames with local Python/Pillow scripts, SVG, canvas, HTML/CSS, or code-native art as a substitute for `$imagegen`. Local scripts may only prepare prompts, create layout guides, validate dimensions, copy selected generated outputs, and write metadata.

## Visual Style

Default style should be small sprite/game-character art:

- compact readable silhouette
- clean outline
- limited palette
- flat cel or pixel-adjacent shading
- clear pose progression across frames
- transparent background by default; use a clean removable chroma-key background only when explicitly requested

If the reference is realistic, painterly, anime-key-art, or highly detailed, simplify it into a readable sprite while preserving identity.

Avoid:

- polished illustration, poster art, app icon rendering, realistic texture, glossy 3D, soft gradients, and high-detail antialiasing
- scenery, UI panels, labels, visible grids, frame numbers, text, speech bubbles, thought bubbles, checkerboard transparency, white backgrounds, black backgrounds, or shadows
- motion arcs, speed lines, blur, smears, afterimages, detached sparkles, loose dust, loose smoke, detached tears, glow, aura, halo, or floor marks
- cropped body parts, overlapping frames, repeated identical tiles, stray pixels, slot-crossing poses, or any pose that invades another cell

Allowed effects must be attached to or overlapping the character silhouette, action-relevant, opaque, hard-edged, and small enough to remain readable inside one `192x208` frame.

## Action Planning

Before calling `$imagegen`, convert the action description or mode into a simple frame plan:

1. Start pose
2. Anticipation or wind-up
3. Main action
4. Follow-through
5. Recovery or loop-compatible ending

For small `n`, compress the plan. For larger `n`, add in-betweens. The first and last frames should work as a loop when the user asks for looping or when using rhythm mode; otherwise prioritize a clear one-shot action.

Keep identity locked across every frame:

- same character species/body type
- same head shape, face, markings, palette, clothing, props, and outline weight
- same camera angle unless the action requires subtle rotation
- same scale and center point across cells

## Visible Progress Plan

For every run, keep a short visible checklist:

1. Getting the action atlas ready.
2. Planning the frame sequence.
3. Generating the atlas.
4. Checking and saving the result.

Only mark a step complete when the relevant file, prompt, image, or validation result exists.

## Default Workflow

1. Prepare the run folder and prompt:

```bash
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/action-sprite-atlas"
python "$SKILL_DIR/scripts/prepare_action_sprite_run.py" \
  --reference /absolute/path/to/reference.png \
  --action "<action description>" \
  --frames <n> \
  --rows <rows> \
  --cols <cols> \
  --name "<optional name>" \
  --output-dir /absolute/path/to/run \
  --force
```

2. Invoke `$imagegen` with:

- the prompt in `prompts/atlas-prompt.md`
- the reference image as the character identity reference
- `references/layout-guide.png` as a layout-only guide if it exists

The output should be a single atlas with the requested row/column layout, not separate images.

3. Inspect the generated candidate before recording it:

- exactly `n` visible frames in the requested `rows x cols` layout
- each frame contains the same character
- frame order clearly expresses the requested action
- transparent background by default; use flat chroma-key only when explicitly requested
- no visible guide marks, text, frame numbers, borders, shadows, motion streaks, detached effects, or scenery
- no cropping, slot crossing, repeated tiles, or identity drift
- for focus mode: laptop remains on the lap/front and at least one frame blinks
- for rhythm mode: frames read as one continuous dance/sing/beat loop, with any character-specific prompt kept coherent
- for merit mode: wooden fish stays fixed, the same limb strikes, and the strike frame visibly contacts the wooden fish

4. Save and validate the selected generated output:

```bash
python "$SKILL_DIR/scripts/finalize_action_sprite_run.py" \
  --run-dir /absolute/path/to/run \
  --source /absolute/path/to/generated-output.png
```

Use `--allow-resize` only when the generated image is visually correct and the mismatch is a small export-size issue. Do not use resizing to fix wrong frame count, broken spacing, cropped characters, or identity drift.

Expected output:

```text
run/
  action_request.json
  prompts/atlas-prompt.md
  references/layout-guide.png
  final/atlas.png
  final/validation.json
```

## Repair Workflow

If validation or visual review fails, regenerate the whole action atlas with a narrower prompt. Do not locally paint, move, duplicate, or invent frames to patch the result.

Use targeted repair language:

- preserve the exact character identity from the reference
- keep exactly `<n>` separate frames in one horizontal row
- keep every frame centered inside a `192x208` slot
- remove the specific failure, such as "no speed lines", "no visible borders", or "do not crop the weapon"

## Rules

- Use `$imagegen` as the visual generation layer.
- Keep the reference image attached for atlas generation.
- Treat user-provided frame count as authoritative.
- Default to `1xN`, `192x208` cells when no layout is specified.
- Interpret `1x4` and `2x4` as rows by columns.
- Use focus/rhythm/merit defaults when the user names those modes and does not provide conflicting geometry.
- Do not create an 8x9 pet atlas unless the user explicitly asks for Codex pet packaging; in that case use `hatch-pet` instead.
- Do not accept outputs with visible text, grids, borders, frame numbers, scenery, shadows, glows, smears, speed lines, loose dust, or detached effects.
- Do not accept identity drift between frames.
- Do not accept merit-mode outputs where the mallet floats, misses, switches limbs, or hits an object other than the wooden fish.
- Do not accept rhythm-mode outputs made of unrelated poses with no coherent motion progression.
- Do not substitute deterministic scripts for missing visual generation.

## Acceptance Criteria

- `final/atlas.png` exists.
- Image size is exactly `(cols * cell_width) x (rows * cell_height)`, unless `--allow-resize` was explicitly used and documented in `validation.json`.
- Atlas contains exactly `frames` cells in the requested layout.
- Visual review confirms the requested action is readable and frame order is sensible.
- Visual review confirms character identity is consistent with the reference image.
- Background is transparent by default, or cleanly removable only when the user explicitly requested chroma-key output; no visible layout guides or text.
- Built-in mode-specific checks pass for focus laptop/blink, rhythm continuity, or merit wooden-fish contact when applicable.
