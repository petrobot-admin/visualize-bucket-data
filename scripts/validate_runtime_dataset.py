#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import tarfile
from pathlib import Path


runtime_only = "--runtime" in sys.argv
arguments = [argument for argument in sys.argv[1:] if argument != "--runtime"]
ROOT = Path(arguments[0]).resolve() if arguments else Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 50 * 1024 * 1024
IGNORED_ROOTS = {".git", ".ci-artifacts", ".ci-deps", ".release"}
CI_FIXTURE = Path("ci/showcase-v9-fixture.tar.gz")


def main() -> int:
    manifest = json.loads((ROOT / "dataset_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("version") != 9:
        raise SystemExit("Dataset manifest version must be 9")
    assets = sorted((ROOT / "showcase").glob("*/model/manifest.json"))
    if len(assets) != 12:
        raise SystemExit(f"Expected 12 model manifests, found {len(assets)}")
    for path in assets:
        model = json.loads(path.read_text(encoding="utf-8"))
        if model.get("schemaVersion") != "2.0" or model.get("configVersion") != 3:
            raise SystemExit(f"Stale model manifest: {path}")
        glb = path.with_name("model.glb")
        if glb.read_bytes()[:4] != b"glTF":
            raise SystemExit(f"Invalid GLB: {glb}")
    layers = list((ROOT / "showcase").glob("*/layers/*/manifest.json"))
    if len(layers) != 16:
        raise SystemExit(f"Expected 16 inspection layers, found {len(layers)}")
    for path in layers:
        layer = json.loads(path.read_text(encoding="utf-8"))
        if (
            layer.get("schemaVersion") != "2.0"
            or layer.get("gridType") != "sparse-tiled-surface-distance"
            or layer.get("cellSizeMm") not in (25, 50, 100)
        ):
            raise SystemExit(f"Invalid sparse physical layer: {path}")
    files = [
        path
        for path in ROOT.rglob("*")
        if path.is_file() and not IGNORED_ROOTS.intersection(path.relative_to(ROOT).parts)
    ]
    oversized = [path for path in files if path.stat().st_size >= MAX_FILE_BYTES]
    if oversized:
        raise SystemExit(f"GitHub-unsafe file is at least 50 MiB: {oversized[0]}")
    if runtime_only:
        forbidden = [
            path for path in files
            if path.suffix.lower() in {".csv", ".xlsx", ".ipynb"}
            or "3d_source" in path.parts
        ]
        if forbidden:
            raise SystemExit(f"Runtime-forbidden source remains: {forbidden[0]}")
    fixture = ROOT / CI_FIXTURE
    if not fixture.is_file():
        raise SystemExit(f"Missing Gitea CI fixture: {CI_FIXTURE}")
    with tarfile.open(fixture, "r:gz") as archive:
        fixture_files = [member for member in archive.getmembers() if member.isfile()]
        unsafe = [
            member.name
            for member in fixture_files
            if Path(member.name).is_absolute() or ".." in Path(member.name).parts
        ]
        if unsafe:
            raise SystemExit(f"Unsafe Gitea CI fixture member: {unsafe[0]}")
        if len(fixture_files) != 318:
            raise SystemExit(
                f"Expected 318 Gitea CI fixture files, found {len(fixture_files)}"
            )
    print(f"Validated dataset 9: {len(assets)} assets, {len(layers)} layers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
