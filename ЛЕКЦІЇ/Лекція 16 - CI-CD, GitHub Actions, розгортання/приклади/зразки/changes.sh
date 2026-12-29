#!/usr/bin/env bash
# Які образи збирати: друкує список проєктів у JSON. Аргументи: з якого коміту, до якого.
set -euo pipefail
files=$(git diff --name-only "$1" "$2")
if grep -qE '^(src/Shop\.Core/|Dockerfile|Directory\.Build)' <<< "$files"; then
  echo '["Shop.Api","Shop.Worker"]'                    # спільне змінює обидва
else
  (grep -oE '^src/Shop\.(Api|Worker)' <<< "$files" || true) |
    sort -u | jq -Rnc '[inputs | ltrimstr("src/")]'
fi
