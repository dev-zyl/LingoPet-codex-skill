#!/usr/bin/env python3
import argparse
import json
import shutil
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and save a generated action sprite atlas.")
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--source", required=True, help="Selected generated atlas image.")
    parser.add_argument("--allow-resize", action="store_true", help="Resize to target dimensions after explicit visual approval.")
    args = parser.parse_args()

    run_dir = Path(args.run_dir).expanduser().resolve()
    source = Path(args.source).expanduser().resolve()
    request_path = run_dir / "action_request.json"
    final_dir = run_dir / "final"
    final_dir.mkdir(parents=True, exist_ok=True)

    if not request_path.exists():
        raise SystemExit(f"missing request file: {request_path}")
    if not source.exists():
        raise SystemExit(f"source image not found: {source}")

    request = json.loads(request_path.read_text(encoding="utf-8"))
    target_size = (int(request["target_width"]), int(request["target_height"]))
    validation = {
        "source": str(source),
        "target_width": target_size[0],
        "target_height": target_size[1],
        "allow_resize": bool(args.allow_resize),
        "errors": [],
        "warnings": [],
    }

    try:
        from PIL import Image
    except Exception as exc:
        validation["warnings"].append(f"Pillow unavailable; copied source without pixel validation: {exc}")
        shutil.copy2(source, final_dir / "atlas.png")
        (final_dir / "validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
        print(json.dumps(validation, indent=2))
        return 0

    with Image.open(source) as image:
        validation["source_width"] = image.width
        validation["source_height"] = image.height
        validation["source_mode"] = image.mode
        output = image.convert("RGBA")

        if image.size != target_size:
            message = f"source size {image.width}x{image.height} does not match target {target_size[0]}x{target_size[1]}"
            if args.allow_resize:
                validation["warnings"].append(message)
                validation["warnings"].append("resized after explicit visual approval")
                output = output.resize(target_size, Image.Resampling.LANCZOS)
            else:
                validation["errors"].append(message)

        if output.mode != "RGBA":
            validation["warnings"].append("output was converted to RGBA")

        if not validation["errors"]:
            output.save(final_dir / "atlas.png")

    (final_dir / "validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps(validation, indent=2))
    return 1 if validation["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
