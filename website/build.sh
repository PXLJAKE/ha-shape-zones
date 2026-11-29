#!/usr/bin/env bash
# Builds the documentation site into website/dist/shape-zones/ and, when a
# version is given, packs it as website/dist/shape-zones-docs-<version>.zip.
#
#   ./build.sh            build only
#   ./build.sh 0.1.0      build and zip
#
# The site is built with a placeholder domain which is removed afterwards.
# The result only contains links that start with /docs/shape-zones/, so the
# folder can be copied to <any domain>/docs/shape-zones/ by hand.
set -euo pipefail
cd "$(dirname "$0")"

PLACEHOLDER="https://shape-zones.invalid"
OUT="dist/shape-zones"

rm -rf dist
mkdocs build --strict

# Remove the placeholder domain from pages, sitemap and search index.
grep -rlF "$PLACEHOLDER" "$OUT" --include='*.html' --include='*.xml' --include='*.json' --include='*.js' \
  | while read -r file; do sed -i "s#${PLACEHOLDER}##g" "$file"; done || true
# The compressed sitemap still contains the domain, the plain one is enough.
rm -f "$OUT/sitemap.xml.gz"

if grep -rqF "shape-zones.invalid" "$OUT"; then
  echo "error: placeholder domain is still present in the output" >&2
  exit 1
fi

if [ "${1:-}" != "" ]; then
  version="${1#v}"
  (cd dist && zip -qr "shape-zones-docs-${version}.zip" shape-zones)
  echo "dist/shape-zones-docs-${version}.zip"
fi
