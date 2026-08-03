#!/usr/bin/env python3
"""Generate and validate compact JPEG previews for the demo media corpus."""

import argparse
import hashlib
import io
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}
MAX_SIZE = (480, 480)
MAX_BYTES = 250 * 1024


def jpeg_thumbnail(data: bytes) -> bytes:
    with Image.open(io.BytesIO(data)) as source:
        image = ImageOps.exif_transpose(source)
        image.thumbnail(MAX_SIZE, Image.Resampling.LANCZOS)
        if image.mode in {"RGBA", "LA"}:
            background = Image.new("RGB", image.size, "white")
            background.paste(image, mask=image.getchannel("A"))
            image = background
        elif image.mode != "RGB":
            image = image.convert("RGB")
        output = io.BytesIO()
        image.save(output, "JPEG", quality=80, optimize=True)
        return output.getvalue()


def video_frame(source: Path) -> bytes:
    for seek in ("1", "0"):
        command = [
            "ffmpeg", "-v", "error", "-ss", seek, "-i", str(source),
            "-frames:v", "1", "-vf",
            "scale='min(480,iw)':'min(480,ih)':force_original_aspect_ratio=decrease",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-",
        ]
        result = subprocess.run(command, capture_output=True)
        if result.returncode == 0 and result.stdout:
            return jpeg_thumbnail(result.stdout)
    raise RuntimeError(f"Unable to decode a frame from {source}")


def generate() -> None:
    for visuals in sorted(ASSETS.glob("*/visuals")):
        thumbnails = visuals.parent / "visualthums"
        thumbnails.mkdir(exist_ok=True)
        for stale in thumbnails.iterdir():
            if stale.is_file():
                stale.unlink()
        for source in sorted(visuals.iterdir()):
            extension = source.suffix.lower()
            if extension not in IMAGE_EXTENSIONS | VIDEO_EXTENSIONS:
                continue
            target = thumbnails / f"{source.stem}.jpg"
            data = (
                jpeg_thumbnail(source.read_bytes())
                if extension in IMAGE_EXTENSIONS
                else video_frame(source)
            )
            target.write_bytes(data)


def validate() -> list[str]:
    errors = []
    manifest = json.loads((ROOT / "dataset_manifest.json").read_text())
    twin = manifest["twin_v1"]
    asset_roots = sorted(path for path in (ROOT / twin["root"]).iterdir() if path.is_dir())
    if len(asset_roots) != twin["asset_count"]:
        errors.append(
            f"Expected {twin['asset_count']} Twin V1 assets, found {len(asset_roots)}"
        )
    for asset_root in asset_roots:
        for relative in twin["required_per_asset"]:
            path = asset_root / relative
            if not path.exists():
                errors.append(f"Missing Twin V1 path: {path.relative_to(ROOT)}")

    for visuals in sorted(ASSETS.glob("*/visuals")):
        thumbnails = visuals.parent / "visualthums"
        expected = {
            f"{source.stem}.jpg"
            for source in visuals.iterdir()
            if source.suffix.lower() in IMAGE_EXTENSIONS | VIDEO_EXTENSIONS
        }
        for thumbnail in thumbnails.iterdir():
            relative = thumbnail.relative_to(ROOT)
            if not thumbnail.is_file() or thumbnail.suffix.lower() != ".jpg":
                errors.append(f"Invalid thumbnail content type: {relative}")
            elif thumbnail.name not in expected:
                errors.append(f"Unreferenced thumbnail: {relative}")
        for source in visuals.iterdir():
            if source.suffix.lower() not in IMAGE_EXTENSIONS | VIDEO_EXTENSIONS:
                continue
            target = thumbnails / f"{source.stem}.jpg"
            if not target.exists():
                errors.append(f"Missing thumbnail: {target.relative_to(ROOT)}")
                continue
            if hashlib.sha256(source.read_bytes()).digest() == hashlib.sha256(target.read_bytes()).digest():
                errors.append(f"Thumbnail duplicates source: {target.relative_to(ROOT)}")
            if target.stat().st_size > MAX_BYTES:
                errors.append(f"Thumbnail exceeds 250 KiB: {target.relative_to(ROOT)}")
            try:
                with Image.open(target) as image:
                    if image.format != "JPEG" or image.width > 480 or image.height > 480:
                        errors.append(f"Invalid JPEG thumbnail: {target.relative_to(ROOT)}")
            except Exception:
                errors.append(f"Unreadable thumbnail: {target.relative_to(ROOT)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the visualthums directories")
    args = parser.parse_args()
    if args.write:
        generate()
    errors = validate()
    if errors:
        print("\n".join(errors))
        return 1
    print("Thumbnail and manifest validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
