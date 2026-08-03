# Dataset v9 CI fixture

`showcase-v9-fixture.tar.gz` is a deterministic, commit-pinned subset of the
runtime dataset for Gitea Actions. It avoids an expensive partial clone while
keeping CI inputs sourced from this repository.

The archive contains profile pictures, legacy tank compatibility media, asset
and inspection summaries, model/layer manifests, and derived EVA statistics and
plots. It intentionally excludes GLBs, layer tiles, raw readings, and videos.
