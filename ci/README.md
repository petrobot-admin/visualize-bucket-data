# Dataset v10 CI fixture

`showcase-v10-fixture.tar.gz` is a deterministic, commit-pinned compact subset of
Dataset v10 for optional local checks and lightweight CI verification. Release
validation defaults to the full sibling `visualize-bucket-data` checkout with
all `.vtwin` and `.viewer.vtwin` packages.

The archive contains `dataset_manifest.json`, `profile-pictures/catalog/v1/`,
`showcase/provenance.json`, `showcase/v10-index.json`, drawings, multi-manhole
BJSON runrenders, inspection reports, attachments, 3D comment thumbnails, and
preserved boiler/chimney manifests and legacy EVA outputs. It intentionally
excludes multi-megabyte `.vtwin` archives, GLBs, layer tiles, and videos.
