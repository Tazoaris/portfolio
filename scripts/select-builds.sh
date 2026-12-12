#!/usr/bin/env bash
set -euo pipefail

MANIFEST="${1:?Release manifest required}"
TARGET="${2:-HEAD}"

bash scripts/release-manifest.sh validate "$MANIFEST"

BASE="$(jq -r '.commit' "$MANIFEST")"

BUILD_NGINX=false
BUILD_BACKEND=false

if [[ "${FORCE_REBUILD:-false}" == "true" ]]; then
    BUILD_NGINX=true
    BUILD_BACKEND=true

elif ! git cat-file -e "${BASE}^{commit}" 2>/dev/null ||
     ! git merge-base --is-ancestor "$BASE" "$TARGET"; then
    BUILD_NGINX=true
    BUILD_BACKEND=true

else
    CHANGES="$(git diff --name-only --no-renames "$BASE" "$TARGET")"

    while IFS= read -r path; do
        case "$path" in
            frontend/*|nginx/*)
                BUILD_NGINX=true
                ;;

            backend/app/*|backend/Dockerfile|backend/requirements.txt)
                BUILD_BACKEND=true
                ;;

            .dockerignore|.github/workflows/*|scripts/select-builds.sh|scripts/release-manifest.sh)
                BUILD_NGINX=true
                BUILD_BACKEND=true
                ;;
        esac
    done <<< "$CHANGES"
fi

printf 'build_nginx=%s\n' "$BUILD_NGINX"
printf 'build_backend=%s\n' "$BUILD_BACKEND"
