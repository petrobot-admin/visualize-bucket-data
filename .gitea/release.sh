#!/usr/bin/env bash
set -Eeuo pipefail
: "${GITHUB_WORKSPACE:?}"
: "${PETROBOT_REPOSITORY:?}"
: "${PETROBOT_GITEA_TOKEN:?CI_GITEA_READ_TOKEN is required}"
: "${PETROBOT_IMAGE_OWNER:?}"
: "${GHCR_TOKEN:?}"
cd "$GITHUB_WORKSPACE"
# The receipt names the tooling actually used for local checks, eliminating
# independent hard-coded SHA pins and the runner's installed-bundle override.
ref="$(python3 - <<'PYTHON'
import json, re
ref = json.load(open('.deployment/validation.json'))['toolingGitSha']
if not re.fullmatch(r'[0-9a-f]{40}', ref): raise SystemExit('Invalid tooling SHA')
print(ref)
PYTHON
)"
tooling="$(mktemp -d)"
credentials="$(mktemp -d)"
builder_started=false
cleanup() {
  if [[ "$builder_started" == true ]]; then docker buildx stop "$PETROBOT_BUILDER" >/dev/null 2>&1 || true; fi
  rm -rf "$tooling" "$credentials"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
git init --quiet "$tooling"
git -C "$tooling" -c "http.extraHeader=Authorization: token $PETROBOT_GITEA_TOKEN" \
  fetch --quiet --depth=1 "$GITHUB_SERVER_URL/visualize/visualize-bk.git" "$ref"
git -C "$tooling" checkout --quiet --detach FETCH_HEAD
python3 "$tooling/deployment/bin/release-record.py" verify --root "$GITHUB_WORKSPACE" --repository "$PETROBOT_REPOSITORY"
# Skip queued/replayed old commits. The global promotion lock handles cross-repo
# serialization; an old workflow must never deploy over a newer main.
latest="$(git -c "http.extraHeader=Authorization: token $PETROBOT_GITEA_TOKEN" ls-remote origin refs/heads/main | cut -f1)"
[[ "$latest" == "$(git rev-parse HEAD)" ]] || { echo "Superseded by a newer main; no deployment."; exit 0; }
export BUILDX_CONFIG="${BUILDX_CONFIG:-/var/lib/gitea-runner/buildx}"
export PETROBOT_BUILDER=visualize-release
mkdir -p "$BUILDX_CONFIG"
export DOCKER_CONFIG="$credentials/docker"
mkdir -p "$DOCKER_CONFIG"
if ! docker buildx inspect "$PETROBOT_BUILDER" >/dev/null 2>&1; then
  docker buildx create --name "$PETROBOT_BUILDER" --driver docker-container \
    --buildkitd-config "$tooling/deployment/runner/buildkitd.toml" \
    --driver-opt memory=2500m,memory-swap=3500m >/dev/null
fi
printf '%s' "$GHCR_TOKEN" | docker login ghcr.io -u "$PETROBOT_IMAGE_OWNER" --password-stdin >/dev/null
if [[ "$PETROBOT_PUBLISH_KIND" == visualize-frontend ]]; then
  export NPM_CONFIG_USERCONFIG="$credentials/npmrc"
  umask 077
  { echo '@petrobot-admin:registry=https://npm.pkg.github.com'; printf '//npm.pkg.github.com/:_authToken=%s\n' "$GHCR_TOKEN"; } >"$NPM_CONFIG_USERCONFIG"
fi
export PETROBOT_SOURCE_URL="$GITHUB_SERVER_URL/$PETROBOT_REPOSITORY"
builder_started=true
bash "$tooling/.gitea/actions/publish/publish.sh"
# Recheck after a potentially long build. Promotion rechecks under its lock too.
export PETROBOT_RELEASE_REPO_ROOT="$GITHUB_WORKSPACE"
export PETROBOT_RELEASE_SHA="$(git rev-parse HEAD)"
bash "$tooling/deployment/bin/promote-components.sh" "$GITHUB_WORKSPACE/.release/descriptor.json"
