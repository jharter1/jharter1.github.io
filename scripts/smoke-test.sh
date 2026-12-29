#!/usr/bin/env bash
# Check that a deployed copy of the site is actually usable:
#   - the stylesheet compiled (an uncompiled one is tiny and still has @use)
#   - every page in the nav, plus a few extras, returns 200
#
# Usage: scripts/smoke-test.sh [base-url]     (default: https://j.hartr.net)
# Local:  scripts/smoke-test.sh http://localhost:4000
#
# Set EXPECT_CSS_SHA (sha256 of the built styles.css) to also require that
# the live stylesheet is the one just built, not the previous deploy's.
#
# Retries for a while, because the Pages CDN can serve the previous
# deploy for a minute or two.
set -uo pipefail

BASE="${1:-https://j.hartr.net}"
BASE="${BASE%/}"
MIN_CSS_BYTES=10000
ATTEMPTS="${ATTEMPTS:-8}"
WAIT="${WAIT:-15}"

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }

check() {
  local failures=0 css size page code pages
  css="$(mktemp)"

  curl -fsS -o "$css" "$BASE/assets/css/styles.css" || { echo "FAIL styles.css did not load"; return 1; }
  size=$(wc -c < "$css" | tr -d ' ')
  if (( size < MIN_CSS_BYTES )); then
    echo "FAIL styles.css is $size bytes (expected at least $MIN_CSS_BYTES)"; failures=1
  elif grep -q '^@use' "$css"; then
    echo "FAIL styles.css still contains @use: Sass was not compiled"; failures=1
  elif [[ -n "${EXPECT_CSS_SHA:-}" ]] && [[ "$(sha256 "$css")" != "$EXPECT_CSS_SHA" ]]; then
    echo "FAIL styles.css is not the build just deployed (yet)"; failures=1
  else
    echo "ok   styles.css ($size bytes)"
  fi
  rm -f "$css"

  # Nav links from the live home page, plus pages that aren't in the nav.
  pages="$(curl -fsS "$BASE/" | sed -n '/<nav/,/<\/nav>/p' | grep -o 'href="/[^"]*"' | cut -d'"' -f2)"
  if [[ -z "$pages" ]]; then
    echo "FAIL no nav links found on the home page"; failures=1
  fi
  for page in $pages /pages/contact/ /404.html; do
    code="$(curl -s -o /dev/null -w '%{http_code}' "$BASE$page")"
    if [[ "$code" == 200 ]]; then echo "ok   $page"; else echo "FAIL $page returned $code"; failures=1; fi
  done

  return "$failures"
}

for (( i = 1; i <= ATTEMPTS; i++ )); do
  echo "--- attempt $i/$ATTEMPTS against $BASE"
  if check; then echo "Smoke test passed."; exit 0; fi
  (( i < ATTEMPTS )) && sleep "$WAIT"
done
echo "Smoke test failed."
exit 1
