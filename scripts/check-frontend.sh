#!/usr/bin/env bash

set -euo pipefail

BASE_URL="${1:-http://127.0.0.1:8080}"

resources=(
    /
    /projects.html
    /experience.html
    /education.html
    /css/style.css
    /js/main.js
    /js/projects.js
    /js/contact.js
    /data/projects.json
    /assets/favicon.svg
    /assets/fonts/dm-sans.woff2
    /assets/fonts/instrument-serif.woff2
    /assets/cv/Tamaz_Kereselidze_CV.pdf
    /assets/images/soc-architecture.svg
    /assets/images/bee-architecture.svg
    /assets/images/devsecops-architecture.svg
)

passed=0
failed=0

echo "===== FRONTEND VERIFICATION ====="
echo "Target: $BASE_URL"
echo

for resource in "${resources[@]}"; do

    if status=$(curl --silent --show-error \
        --connect-timeout 3 \
        --max-time 10 \
        --output /dev/null \
        --write-out '%{http_code}' \
        "${BASE_URL}${resource}") && [[ "$status" == "200" ]]; then

        printf 'PASS  %s  %s\n' "$status" "$resource"
        passed=$((passed + 1))

    else

        printf 'FAIL  %s  %s\n' "${status:-000}" "$resource"
        failed=$((failed + 1))

    fi

done

echo
echo "===== RESULTS ====="
echo "Passed: $passed"
echo "Failed: $failed"

if (( failed > 0 )); then
    exit 1
fi

echo "All frontend resource checks passed."
