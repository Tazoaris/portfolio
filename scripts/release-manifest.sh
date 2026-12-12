#!/usr/bin/env bash
set -euo pipefail

REGISTRY="ghcr.io/tazoaris"
RELEASE_IMAGE="${REGISTRY}/portfolio-release"

validate_manifest() {
    jq -e '
        type == "object" and
        (.commit | test("^[a-f0-9]{40}$")) and
        (.images.nginx | test("^ghcr\\.io/tazoaris/portfolio-nginx@sha256:[a-f0-9]{64}$")) and
        (.images.backend | test("^ghcr\\.io/tazoaris/portfolio-backend@sha256:[a-f0-9]{64}$"))
    ' "$1" > /dev/null
}

fetch_manifest() {
    local destination="$1"

    docker pull "${RELEASE_IMAGE}:current" >&2

    local container_id
    container_id="$(docker create "${RELEASE_IMAGE}:current" /unused)"

    if ! docker cp "$container_id:/release.json" "$destination"; then
        docker rm "$container_id" >/dev/null
        return 1
    fi

    docker rm "$container_id" >/dev/null

    validate_manifest "$destination"
}

publish_manifest() (
    local source="$1"

    validate_manifest "$source"

    local commit
    commit="$(jq -r '.commit' "$source")"

    local release_tag
    release_tag="${commit}-${GITHUB_RUN_ID:?}-${GITHUB_RUN_ATTEMPT:?}"

    local work_dir
    work_dir="$(mktemp -d)"

    trap 'rm -rf -- "$work_dir"' EXIT

    cp "$source" "$work_dir/release.json"

    cat > "$work_dir/Dockerfile" <<'DOCKERFILE'
FROM scratch
LABEL org.opencontainers.image.source="https://github.com/Tazoaris/portfolio"
LABEL org.opencontainers.image.title="Portfolio Release Manifest"
COPY release.json /release.json
DOCKERFILE

    docker build \
        --platform linux/amd64 \
        --tag "${RELEASE_IMAGE}:${release_tag}" \
        "$work_dir"

    docker push "${RELEASE_IMAGE}:${release_tag}"

    docker tag \
        "${RELEASE_IMAGE}:${release_tag}" \
        "${RELEASE_IMAGE}:current"

    docker push "${RELEASE_IMAGE}:current"
)

case "${1:-}" in
    validate)
        validate_manifest "${2:?Manifest path required}"
        ;;
    fetch)
        fetch_manifest "${2:?Destination path required}"
        ;;
    publish)
        publish_manifest "${2:?Manifest path required}"
        ;;
    *)
        echo "Usage: $0 {validate|fetch|publish} FILE" >&2
        exit 1
        ;;
esac
