#!/bin/bash
# Re-vendor the playwright-cli skill from the latest @playwright/cli release.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; TMP="$(mktemp -d)"
npm --prefix "$TMP" install --silent @playwright/cli@latest
SRC="$TMP/node_modules/playwright-core/lib/tools/skills/playwright-cli"
DST="$ROOT/plugins/qa-browser/skills/playwright-cli"
cp "$SRC/SKILL.md" "$DST/SKILL.md"
cp -R "$SRC/references/." "$DST/references/"
cp "$TMP/node_modules/playwright-core/LICENSE" "$TMP/node_modules/playwright-core/NOTICE" "$DST/"
echo "Vendored @playwright/cli $(node -p "require(\"$TMP/node_modules/@playwright/cli/package.json\").version"). Update VENDORED.md, check for removed reference files, bump plugin.json version."
