#!/usr/bin/env python3
import argparse
import json
import re
import shutil
from pathlib import Path


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = value.strip("-")
    return value or "action-sprite"


def write_layout_guide(path: Path, rows: int, cols: int, cell_width: int, cell_height: int) -> bool:
    try:
        from PIL import Image, ImageDraw
    except Exception:
        return False

    width = cols * cell_width
    height = rows * cell_height
    image = Image.new("RGBA", (width, height), (255, 0, 255, 255))
    draw = ImageDraw.Draw(image)
    for index in range(rows * cols):
        row = index // cols
        col = index % cols
        x0 = col * cell_width
        y0 = row * cell_height
        x1 = x0 + cell_width - 1
        y1 = y0 + cell_height - 1
        draw.rectangle((x0, y0, x1, y1), outline=(0, 255, 255, 255), width=2)
        cx = x0 + cell_width // 2
        cy = y0 + cell_height // 2
        draw.line((cx - 8, cy, cx + 8, cy), fill=(0, 255, 255, 255), width=1)
        draw.line((cx, cy - 8, cx, cy + 8), fill=(0, 255, 255, 255), width=1)
    image.save(path)
    return True


def build_prompt(args: argparse.Namespace, reference_copy: Path, guide_created: bool) -> str:
    target_width = args.cols * args.cell_width
    target_height = args.rows * args.cell_height
    reading_order = (
        "left to right in the single row"
        if args.rows == 1
        else "left to right across each row, then top row before bottom row"
    )
    guide_line = (
        "- Use the attached layout guide only for cell count, spacing, centering, and safe padding. Do not copy any guide pixels, boxes, borders, colors, center marks, or background into the output.\n"
        if guide_created
        else ""
    )
    return f"""Create a single character action sprite atlas.

Reference image: {reference_copy}
Action: {args.action}
Frame count: {args.frames}
Atlas geometry: {args.rows} row(s) by {args.cols} column(s).
Cell size: {args.cell_width}x{args.cell_height} px.
Final target size: {target_width}x{target_height} px.
Frame reading order: {reading_order}.

Frame plan:
- Show a readable start pose, anticipation/wind-up, main action, follow-through, and recovery/loop-compatible ending.
- Compress or add in-betweens as needed so exactly {args.frames} frames communicate the action.
- Keep the character centered and similarly scaled in every cell.

Identity lock:
- Preserve the same character from the reference image across all frames.
- Keep the same species/body type, head shape, face, markings, palette, clothing, props, outline weight, and overall silhouette.
- Simplify highly detailed reference art into clean sprite/game-character art if needed.

Sprite constraints:
- One complete atlas only, not separate images.
- Exactly {args.frames} visible character poses, one per cell.
- Transparent background by default. Use a flat chroma-key background only if the user explicitly requested chroma-key or green-screen output.
{guide_line}- No visible text, labels, frame numbers, grid lines, borders, UI panels, scenery, checkerboard transparency, white background, black background, shadows, glow, blur, smears, speed lines, motion arcs, afterimages, loose dust, detached sparkles, or detached effects.
- No cropped body parts, overlapping frames, repeated identical tiles, stray pixels, or poses crossing into neighboring cells.

Style notes: {args.style_notes or "small readable sprite art, compact silhouette, clean outline, limited palette, flat cel or pixel-adjacent shading"}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare an action sprite atlas generation run.")
    parser.add_argument("--reference", required=True, help="Absolute or resolvable path to the character reference image.")
    parser.add_argument("--action", required=True, help="Action description for the generated atlas.")
    parser.add_argument("--frames", required=True, type=int, help="Number of frames in the atlas.")
    parser.add_argument("--name", default="", help="Optional character/output name.")
    parser.add_argument("--cell-width", default=192, type=int)
    parser.add_argument("--cell-height", default=208, type=int)
    parser.add_argument("--rows", default=1, type=int, help="Atlas row count. Default: 1.")
    parser.add_argument("--cols", default=0, type=int, help="Atlas column count. Default: frames.")
    parser.add_argument("--style-notes", default="")
    parser.add_argument("--output-dir", default="", help="Run directory. Defaults to ./action-sprite-runs/<slug>.")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if args.frames <= 0:
        raise SystemExit("--frames must be a positive integer")
    if args.rows <= 0:
        raise SystemExit("--rows must be a positive integer")
    if args.cols == 0:
        args.cols = args.frames
    if args.cols <= 0:
        raise SystemExit("--cols must be a positive integer")
    if args.rows * args.cols != args.frames:
        raise SystemExit("--rows * --cols must equal --frames")
    if args.cell_width <= 0 or args.cell_height <= 0:
        raise SystemExit("--cell-width and --cell-height must be positive integers")

    reference = Path(args.reference).expanduser().resolve()
    if not reference.exists():
        raise SystemExit(f"reference image not found: {reference}")

    base_name = args.name or reference.stem
    slug = slugify(f"{base_name}-{args.frames}f-{args.rows}x{args.cols}")
    run_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else (Path.cwd() / "action-sprite-runs" / slug).resolve()

    if run_dir.exists() and args.force:
        shutil.rmtree(run_dir)
    elif run_dir.exists() and any(run_dir.iterdir()):
        raise SystemExit(f"run directory already exists and is not empty: {run_dir}")

    prompts_dir = run_dir / "prompts"
    refs_dir = run_dir / "references"
    final_dir = run_dir / "final"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    refs_dir.mkdir(parents=True, exist_ok=True)
    final_dir.mkdir(parents=True, exist_ok=True)

    reference_copy = refs_dir / f"character-reference{reference.suffix.lower()}"
    shutil.copy2(reference, reference_copy)

    guide_path = refs_dir / "layout-guide.png"
    guide_created = write_layout_guide(guide_path, args.rows, args.cols, args.cell_width, args.cell_height)

    request = {
        "name": base_name,
        "action": args.action,
        "frames": args.frames,
        "rows": args.rows,
        "cols": args.cols,
        "cell_width": args.cell_width,
        "cell_height": args.cell_height,
        "target_width": args.cols * args.cell_width,
        "target_height": args.rows * args.cell_height,
        "source_reference": str(reference),
        "reference": str(reference_copy),
        "layout_guide": str(guide_path) if guide_created else None,
        "style_notes": args.style_notes,
    }

    (run_dir / "action_request.json").write_text(json.dumps(request, indent=2), encoding="utf-8")
    (prompts_dir / "atlas-prompt.md").write_text(build_prompt(args, reference_copy, guide_created), encoding="utf-8")

    print(json.dumps({
        "run_dir": str(run_dir),
        "prompt": str(prompts_dir / "atlas-prompt.md"),
        "reference": str(reference_copy),
        "layout_guide": str(guide_path) if guide_created else None,
        "target_size": [request["target_width"], request["target_height"]],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
