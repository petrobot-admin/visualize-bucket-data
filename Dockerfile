# syntax=docker/dockerfile:1.7
FROM alpine:3.22@sha256:14358309a308569c32bdc37e2e0e9694be33a9d99e68afb0f5ff33cc1f695dce

ARG VERSION=10
ARG GIT_SHA=development
ARG BUILD_TIME=unknown
LABEL org.opencontainers.image.title="PetroBot Visualize showcase dataset" \
      org.opencontainers.image.source="http://10.0.0.220/visualize/visualize-bucket-data" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${GIT_SHA}" \
      org.opencontainers.image.created="${BUILD_TIME}" \
      in.petrobot.dataset.version="10" \
      in.petrobot.schema.version="baseline-1"

WORKDIR /dataset
COPY . /dataset
RUN test "$(grep -o '\"version\": 10' dataset_manifest.json)" \
    && ! find /dataset -type f \( -name '*.xlsx' -o -name '*.ipynb' \) -print -quit | grep -q . \
    && ! find /dataset -type f -name '*.csv' ! -path '*/attachments/*' -print -quit | grep -q . \
    && test "$(find showcase -mindepth 1 -maxdepth 1 -type d | wc -l)" -eq 8 \
    && test "$(find reference/boiler-chimney -mindepth 1 -maxdepth 1 -type d | wc -l)" -eq 4 \
    && test "$(find showcase -path '*/packages/*.vtwin' -type f | wc -l)" -eq 12 \
    && test "$(find showcase -path '*/viewer/*.viewer.vtwin' -type f | wc -l)" -eq 12 \
    && find reference/boiler-chimney -path '*/model/model.glb' -type f | grep -q .

USER 65532:65532
CMD ["true"]
