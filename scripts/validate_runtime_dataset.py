#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import sys
import tarfile
import zipfile
from pathlib import Path


runtime_only = "--runtime" in sys.argv
arguments = [argument for argument in sys.argv[1:] if argument != "--runtime"]
ROOT = Path(arguments[0]).resolve() if arguments else Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 50 * 1024 * 1024
IGNORED_ROOTS = {".git", ".ci-artifacts", ".ci-deps", ".release", ".v10-stage"}
CI_FIXTURE = Path("ci/showcase-v10-fixture.tar.gz")


def validate_tile_pack(layer: dict, size: int, path: Path) -> None:
    """The tiles of a layer lie in one file, one after the other, without gaps."""
    pack = layer.get("tilePack") or {}
    if pack.get("version") != 1 or pack.get("bytes") != size:
        raise SystemExit(f"Invalid tile pack in {path}")
    blobs = []
    for item in layer["thicknessLayers"]:
        for row in item["packedTiles"]:
            blobs += [(row[3], row[4]), (row[5], row[6])]
        for level in (item.get("pyramid") or {}).get("levels", []):
            blobs += [(row[2], row[3]) for row in level["packedTiles"]]
    end = 0
    for start, length in sorted(blobs):
        if start != end:
            raise SystemExit(f"Invalid tile list in {path}")
        end += length
    if end != size:
        raise SystemExit(f"Invalid tile list in {path}")


def validate_vtwin_exchange(path: Path, *, expect_model: bool) -> None:
    with zipfile.ZipFile(path, "r") as zf:
        names = {n for n in zf.namelist() if not n.endswith("/")}
        if "package.json" not in names:
            raise SystemExit(f"Missing package.json in {path}")
        pkg = json.loads(zf.read("package.json").decode("utf-8"))
        if pkg.get("format") != "visualize-twin-package" or pkg.get("packageVersion") != 2:
            raise SystemExit(f"Invalid exchange package envelope in {path}")
        files = pkg.get("files") or {}
        actual = names - {"package.json"}
        if set(files) != actual:
            raise SystemExit(f"File index mismatch in {path}: extra={actual - set(files)} missing={set(files) - actual}")
        for name, meta in files.items():
            raw = zf.read(name)
            if len(raw) != meta.get("bytes"):
                raise SystemExit(f"Size mismatch for {name} in {path}")
            if hashlib.sha256(raw).hexdigest() != str(meta.get("sha256", "")).lower():
                raise SystemExit(f"SHA-256 mismatch for {name} in {path}")
        if expect_model:
            model = pkg.get("model") or {}
            if model.get("configVersion") != 4:
                raise SystemExit(f"Expected configVersion 4 in {path}, got {model.get('configVersion')}")
            if zf.read("model/model.glb")[:4] != b"glTF":
                raise SystemExit(f"Invalid GLB in {path}")
            layer = json.loads(zf.read("inspection/layer/manifest.json").decode("utf-8"))
            if layer.get("schemaVersion") != "2.0" or layer.get("cellSizeMm") not in (25, 50, 100):
                raise SystemExit(f"Invalid layer manifest in {path}")
            layers = layer.get("thicknessLayers") or []
            if not any(l.get("runLabels") for l in layers) or not any(l.get("runDetails") for l in layers):
                raise SystemExit(f"Missing runLabels/runDetails in {path}")
            validate_tile_pack(layer, len(zf.read("inspection/layer/tiles.twp")), path)
            # The last number of a tile says whether it has baked gap fill.
            if not any(row[7] for l in layers for row in l["packedTiles"]):
                raise SystemExit(f"Missing baked gap fill in {path}")
        else:
            if pkg.get("model") is not None:
                raise SystemExit(f"Expected model: null in model-less package {path}")
        stats_decl = pkg.get("statistics")
        if not isinstance(stats_decl, dict) or stats_decl.get("path") != "statistics/statistics.json":
            raise SystemExit(f"Missing Studio statistics declaration in {path}")
        stats = json.loads(zf.read("statistics/statistics.json").decode("utf-8"))
        if stats.get("schema") != "petrobot.zone.statistics" or stats.get("version") != 1:
            raise SystemExit(f"Invalid Studio statistics schema in {path}")
        if len(stats.get("zones") or []) != stats_decl.get("zones"):
            raise SystemExit(f"Statistics zone count mismatch in {path}")
        gal_decl = pkg.get("gallery")
        if not isinstance(gal_decl, dict) or gal_decl.get("path") != "gallery/gallery.json":
            raise SystemExit(f"Missing Studio gallery declaration in {path}")
        gal = json.loads(zf.read("gallery/gallery.json").decode("utf-8"))
        if gal.get("schema") != "petrobot.gallery" or gal.get("version") != 1:
            raise SystemExit(f"Invalid Studio gallery schema in {path}")
        if len(gal.get("groups") or []) != gal_decl.get("groups") or len(gal.get("items") or []) != gal_decl.get("items"):
            raise SystemExit(f"Gallery counts mismatch in {path}")


def main() -> int:
    manifest = json.loads((ROOT / "dataset_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("version") != 10:
        raise SystemExit("Dataset manifest version must be 10")

    studio_vtwins = sorted((ROOT / "showcase").glob("*/packages/*.vtwin"))
    if len(studio_vtwins) != 18:
        raise SystemExit(f"Expected 18 Studio exchange .vtwin packages, found {len(studio_vtwins)}")
    for pkg_path in studio_vtwins:
        validate_vtwin_exchange(pkg_path, expect_model=True)

    viewer_vtwins = sorted((ROOT / "showcase").glob("*/viewer/*.viewer.vtwin"))
    if len(viewer_vtwins) != 12:
        raise SystemExit(f"Expected 12 encrypted .viewer.vtwin packages, found {len(viewer_vtwins)}")
    for vpath in viewer_vtwins:
        if not vpath.read_bytes().startswith(b"VTWINENC"):
            raise SystemExit(f"Expected VTWINENC container in {vpath}")

    modelless_vtwins = sorted((ROOT / "reference" / "boiler-chimney").glob("*/packages/*.vtwin"))
    if len(modelless_vtwins) != 2:
        raise SystemExit(f"Expected 2 model-less .vtwin packages, found {len(modelless_vtwins)}")
    for mpath in modelless_vtwins:
        validate_vtwin_exchange(mpath, expect_model=False)

    ref_layers = sorted((ROOT / "reference" / "boiler-chimney").glob("*/layers/*/manifest.json"))
    if len(ref_layers) != 4:
        raise SystemExit(f"Expected 4 reference layers, found {len(ref_layers)}")
    for path in ref_layers:
        validate_tile_pack(
            json.loads(path.read_text(encoding="utf-8")), (path.parent / "tiles.twp").stat().st_size, path
        )

    ref_models = sorted((ROOT / "reference" / "boiler-chimney").glob("*/model/manifest.json"))
    if len(ref_models) != 4:
        raise SystemExit(f"Expected 4 preserved boiler/chimney reference models, found {len(ref_models)}")
    for path in ref_models:
        model = json.loads(path.read_text(encoding="utf-8"))
        if model.get("schemaVersion") != "2.0" or model.get("configVersion") != 3:
            raise SystemExit(f"Invalid preserved reference model manifest: {path}")
        glb = path.with_name("model.glb")
        if glb.read_bytes()[:4] != b"glTF":
            raise SystemExit(f"Invalid GLB: {glb}")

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
            if (path.suffix.lower() in {".xlsx", ".ipynb"} or "3d_source" in path.parts)
            or (path.suffix.lower() == ".csv" and "attachments" not in path.parts)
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
        if len(fixture_files) != 134:
            raise SystemExit(f"Expected 134 files in Gitea CI fixture, found {len(fixture_files)}")

    print(
        f"Validated dataset 10: {len(studio_vtwins)} Studio .vtwin, "
        f"{len(viewer_vtwins)} .viewer.vtwin, {len(modelless_vtwins)} model-less .vtwin, "
        f"{len(ref_models)} boiler/chimney reference models"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
