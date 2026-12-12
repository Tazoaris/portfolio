#!/usr/bin/env bash

set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8080}"

PASSED=0
FAILED=0

check() {
    local description="$1"
    local expected="$2"

    shift 2

    local actual

    actual=$(curl \
        --silent \
        --show-error \
        --connect-timeout 3 \
        --max-time 10 \
        --output /dev/null \
        --write-out '%{http_code}' \
        "$@") || actual="ERROR"

    if [[ "$actual" == "$expected" ]]; then
        printf 'PASS  %-40s %s\n' "$description" "$actual"
        PASSED=$((PASSED + 1))
    else
        printf 'FAIL  %-40s expected=%s actual=%s\n' \
            "$description" "$expected" "$actual"

        FAILED=$((FAILED + 1))
    fi
}

VALID_JSON='{
    "name": "Test User",
    "email": "test@example.com",
    "subject": "Security test",
    "message": "Testing the integrated application."
}'

INVALID_JSON='{
    "name": "A",
    "email": "invalid",
    "subject": "X",
    "message": "Hi"
}'

EXTRA_FIELD_JSON='{
    "name": "Test User",
    "email": "test@example.com",
    "subject": "Security test",
    "message": "Testing unexpected input fields.",
    "admin": true
}'

echo "===== API SECURITY VERIFICATION ====="

check "Health endpoint" 200 \
    "$BASE_URL/api/health"

check "Valid contact submission" 200 \
    -X POST \
    -H 'Content-Type: application/json' \
    -d "$VALID_JSON" \
    "$BASE_URL/api/contact"

# Allow the contact rate limiter to recover.
sleep 13

check "Invalid contact submission" 422 \
    -X POST \
    -H 'Content-Type: application/json' \
    -d "$INVALID_JSON" \
    "$BASE_URL/api/contact"

sleep 13

check "Unexpected JSON field" 422 \
    -X POST \
    -H 'Content-Type: application/json' \
    -d "$EXTRA_FIELD_JSON" \
    "$BASE_URL/api/contact"

sleep 13

check "Malformed JSON" 422 \
    -X POST \
    -H 'Content-Type: application/json' \
    -d '{"invalid":' \
    "$BASE_URL/api/contact"

check "GET contact endpoint" 403 \
    "$BASE_URL/api/contact"

check "DELETE health endpoint" 403 \
    -X DELETE "$BASE_URL/api/health"

check "POST static homepage" 403 \
    -X POST "$BASE_URL/"

check "Unknown API endpoint" 404 \
    "$BASE_URL/api/nonexistent"

check "Hidden environment file" 403 \
    "$BASE_URL/.env"

check "Hidden Git directory" 403 \
    "$BASE_URL/.git/config"

check "Swagger documentation" 404 \
    "$BASE_URL/docs"

check "ReDoc documentation" 404 \
    "$BASE_URL/redoc"

check "OpenAPI schema" 404 \
    "$BASE_URL/openapi.json"

echo
echo "===== RESULTS ====="
echo "Passed: $PASSED"
echo "Failed: $FAILED"

if (( FAILED > 0 )); then
    exit 1
fi

echo "All API security checks passed."
