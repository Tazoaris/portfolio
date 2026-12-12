#!/usr/bin/env bash

set -euo pipefail

TRIVY_IMAGE='ghcr.io/aquasecurity/trivy@sha256:2549d88efbca87517ad102cbd43e741624b5ecd04cb86fa17798774f5a80844c'

REPORT_DIR="${1:-$(mktemp -d)}"

mkdir -p "$REPORT_DIR"
REPORT_DIR="$(realpath "$REPORT_DIR")"

WORK_DIR="$(mktemp -d)"

trap 'rm -rf -- "$WORK_DIR"' EXIT

mkdir -p "$WORK_DIR/cache"
mkdir -p "$WORK_DIR/images"

docker pull "$TRIVY_IMAGE"

run_trivy() {
    docker run --rm \
        --read-only \
        --cap-drop ALL \
        --security-opt no-new-privileges:true \
        --user "$(id -u):$(id -g)" \
        --tmpfs /tmp:rw,noexec,nosuid,nodev,size=512m \
        -e HOME=/tmp \
        -v "$WORK_DIR/cache:/cache:rw" \
        -v "$WORK_DIR/images:/images:ro" \
        -v "$REPORT_DIR:/reports:rw" \
        "$TRIVY_IMAGE" \
        --cache-dir /cache \
        "$@"
}

echo "===== UPDATE TRIVY DATABASE ====="

run_trivy image --download-db-only

FAILED=0

for component in nginx backend; do

    IMAGE="portfolio-${component}:dev"

    echo "===== EXPORT IMAGE: $IMAGE ====="

    docker image save \
        --output "$WORK_DIR/images/${component}.tar" \
        "$IMAGE"

    echo "===== FULL VULNERABILITY REPORT: $IMAGE ====="

    run_trivy image \
        --input "/images/${component}.tar" \
        --scanners vuln \
        --skip-db-update \
        --format table \
        --exit-code 0 \
        | tee "$REPORT_DIR/${component}-vulnerabilities.txt"

    echo "===== GENERATE SBOM: $IMAGE ====="

    run_trivy image \
        --input "/images/${component}.tar" \
        --skip-db-update \
        --format cyclonedx \
        --output "/reports/${component}-sbom.json"

    echo "===== SECURITY GATE: $IMAGE ====="

    if run_trivy image \
        --input "/images/${component}.tar" \
        --scanners vuln \
        --skip-db-update \
        --severity HIGH,CRITICAL \
        --ignore-unfixed \
        --exit-code 1; then

        echo "PASS: $IMAGE"

    else

        echo "FAIL: $IMAGE"
        FAILED=1

    fi

done

echo "===== REPORT LOCATION ====="
echo "$REPORT_DIR"

if (( FAILED > 0 )); then
    echo "Container security validation failed."
    exit 1
fi

echo "All container security gates passed."
