# Visualize runtime demo dataset

Deployment for all components: [deployment.md](deployment.md). Tests run locally; Gitea builds and deploys.


Dataset v9 contains the client-ready synthetic Visualize showcase: 12 assets,
16 inspections, published physical-v3 models, sparse physical-v2 inspection
layers, derived statistics, reports, drawings, and web-optimized media.

All asset identities, condition readings, findings, and recommendations are
fabricated demonstration data. Public company identity and approximate facility
context are retained only to make the sales workflow realistic.

Large raw EVA readings, processing notebooks, and legacy GLB sources are not
runtime inputs and are intentionally excluded. Their complete originals and the
pre-v9 Git history are preserved in `visualize-bucket-data-legacy-20260803` and
the verified local recovery bundle.

Validate a checkout with:

```sh
python3 scripts/validate_runtime_dataset.py --runtime
```

CI consumers download the commit-pinned `ci/showcase-v9-fixture.tar.gz`
artifact instead of negotiating a 570 MiB partial-clone pack with Gitea. The
archive contains only the 14 MiB of manifests, derived EVA outputs, profile
pictures, and compatibility fixtures used by the Dockerized quality suites.
