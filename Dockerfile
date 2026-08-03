# syntax=docker/dockerfile:1.7
FROM alpine:3.22@sha256:14358309a308569c32bdc37e2e0e9694be33a9d99e68afb0f5ff33cc1f695dce

ARG VERSION=9
ARG GIT_SHA=development
ARG BUILD_TIME=unknown
LABEL org.opencontainers.image.title="PetroBot Visualize showcase dataset" \
      org.opencontainers.image.source="http://10.0.0.220/visualize/visualize-bucket-data" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${GIT_SHA}" \
      org.opencontainers.image.created="${BUILD_TIME}" \
      in.petrobot.dataset.version="9" \
      in.petrobot.schema.version="baseline-1"

WORKDIR /dataset
COPY . /dataset
RUN test "$(grep -o '\"version\": 9' dataset_manifest.json)" \
    && ! find /dataset -type f \( -name '*.csv' -o -name '*.xlsx' -o -name '*.ipynb' \) -print -quit | grep -q . \
    && test "$(find showcase -mindepth 1 -maxdepth 1 -type d | wc -l)" -eq 12 \
    && find showcase -path '*/model/model.glb' -type f | grep -q .

USER 65532:65532
CMD ["true"]
