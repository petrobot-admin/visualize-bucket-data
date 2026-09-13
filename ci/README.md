# Dataset v9 CI fixture

`showcase-v9-fixture.tar.gz` is a deterministic, commit-pinned subset of the
runtime dataset for optional local checks. Gitea no longer downloads this fixture
or runs application tests. Release validation defaults to the full sibling data
checkout; a compact fixture run cannot replace full media/3D validation.

The archive contains profile pictures, legacy tank compatibility media, asset
and inspection summaries, model/layer manifests, and derived EVA statistics and
plots. It intentionally excludes GLBs, layer tiles, raw readings, and videos.
