# Visualize runtime demo dataset (v10)

Deployment for all components: [deployment.md](deployment.md). Tests run locally; Gitea builds and deploys.

Dataset **v10** contains the client-ready synthetic Visualize showcase aligned with **Visualize Studio 0.38.1**, **DataPush Twin Studio Import**, and **Visualize Portal**:

- **8 Twin Studio assets (12 inspections)** stored strictly as **`.vtwin`** exchange packages (`showcase/<ASSET>/packages/*.vtwin`) plus companion encrypted **`*.viewer.vtwin`** customer packages (`showcase/<ASSET>/viewer/*.viewer.vtwin`):
  - **v4 3D models (`configVersion: 4`)**: floor fittings (`bottom_sump`, `heating_coil`, `drain`), piping fittings, surface-only fitting metadata, and `showDirections: false` coverage (`DEMO-DIG-TK-006`).
  - **JIT thickness layers**: multi-resolution pyramid tiles (`pyramid.levels`), baked gap-fill rule 2 (`gaps.bin` / `gapsKey`), on-model `runLabels`, collapsible Runs panel `runDetails` (with `assetInfo`, travel direction, minimum probe/distance), and multi-band thickness contrast for the Viewer thickness range filter.
  - **Published Studio Zone Statistics (`statistics/statistics.json`)**: `petrobot.zone.statistics` v1 computed directly by `@petrobot-admin/twin-engine` (bottom, annular, shell, and other zones, histograms, EVA GEV curves, remaining life, MRT, tank summary).
  - **Published Studio Gallery (`gallery/gallery.json` + media/thumbs)**: `petrobot.gallery` v1 with named groups, group notes, flagged findings, item notes, images, and MP4 videos.
- **4 Boiler & Chimney reference assets (4 inspections)** preserved under `reference/boiler-chimney/` as `configVersion: 3` (`physical-v3`) reference models for future Studio Boiler & Chimney templates:
  - `DEMO-PAN-BLR-WT` (insp 4) & `DEMO-GUJ-BLR-FT` (insp 12): include **model-less `.vtwin` (`model: null`)** packages delivering Studio zone statistics and Studio gallery.
  - `DEMO-PAR-STK-120` (insp 8): exercises `statistics_state='legacy'` & `gallery_state='legacy'` backward compatibility.
  - `DEMO-DIG-STK-030` (insp 16): exercises `statistics_state='off'` & `gallery_state='off'`.
- **Supporting artifacts**: multi-manhole `bottom.bjson` layouts (`@petrobot-admin/tank-viewer@1.3.0`), 3D screenshot comments (`comments/*.jpg` + `comments.json`), individual asset drawings + `drawing.zip`, PDF inspection reports, catalog `attachments/` (`ut_spot_readings.csv`), and the 24-entry `profile-pictures/catalog/v1` set.

All asset identities, condition readings, findings, and recommendations are fabricated demonstration data.

The DataPush packages and the reference layers have package version 2 (all tiles of a layer in one
`tiles.twp`), the only version that DataPush and the portal read. The `*.viewer.vtwin` customer files
still have version 1; the Viewer opens both. To bring older files up to date, run this in a checkout
of `visualize-fr` (current files stay as they are):

```sh
node packages/twin-engine/scripts/convert-packages.ts <package.vtwin or layer folder> …
```

Validate a checkout with:

```sh
python3 scripts/validate_runtime_dataset.py --runtime
```

CI consumers download the commit-pinned `ci/showcase-v10-fixture.tar.gz` artifact for fast Dockerized quality suites.
