#!/usr/bin/env python3
"""Build the deterministic compact CI fixture tarball for Dataset v10.

Excludes heavy .vtwin / .viewer.vtwin archives, legacy drawing.zip, and full-size
reference images so the CI fixture stays well under GitHub/Gitea size limits while
retaining dataset_manifest.json, profile-pictures, showcase reports/drawings/runrender/
comments, and reference boiler/chimney models/layers.
"""
from __future__ import annotations

import hashlib
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_TAR = ROOT / "ci" / "showcase-v10-fixture.tar.gz"
OUT_SHA = ROOT / "ci" / "showcase-v10-fixture.sha256"
DETERMINISTIC_MTIME = 1782345600  # 2026-06-25T00:00:00Z

INCLUDE_ROOTS = ("dataset_manifest.json", "profile-pictures", "showcase", "reference")


def should_exclude(rel: Path) -> bool:
    posix = rel.as_posix()
    parts = rel.parts
    if any(p.startswith(".") for p in parts):
        return True
    if posix.endswith(".vtwin") or posix.endswith(".viewer.vtwin"):
        return True
    if parts[0] == "reference" and len(parts) >= 4:
        if parts[-1] == "drawing.zip":
            return True
        if "visuals" in parts:
            return True
        if "layers" in parts and parts[-1] == "strings.json":
            return True
    return False


def main() -> int:
    files: list[Path] = []
    for entry in INCLUDE_ROOTS:
        target = ROOT / entry
        if target.is_file():
            files.append(target)
        elif target.is_dir():
            for path in sorted(target.rglob("*")):
                if path.is_file() and not should_exclude(path.relative_to(ROOT)):
                    files.append(path)

    OUT_TAR.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(OUT_TAR, "w:gz", compresslevel=9) as tf:
        for path in sorted(files):
            rel = path.relative_to(ROOT).as_posix()
            info = tf.gettarinfo(str(path), arcname=rel)
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            info.mtime = DETERMINISTIC_MTIME
            with path.open("rb") as fh:
                tf.addfile(info, fh)

    digest = hashlib.sha256(OUT_TAR.read_bytes()).hexdigest()
    OUT_SHA.write_text(f"{digest}  {OUT_TAR.name}\n", encoding="utf-8")
    size_mib = OUT_TAR.stat().st_size / (1024 * 1024)
    print(f"Built {OUT_TAR.name}: {len(files)} files, {size_mib:.2f} MiB, sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
