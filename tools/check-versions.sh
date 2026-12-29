#!/bin/bash
# The version is written in three places. Fails if the installer or the landing page differs from PKGBUILD.
set -euo pipefail
cd "$(dirname "$0")/.."

want=$(sed -n 's/^pkgver=//p' PKGBUILD)
[[ -n $want ]] || { echo "no pkgver in PKGBUILD" >&2; exit 1; }
bad=0

# check <file> <pattern>: \K in the pattern marks where the version starts.
check() {
  local found
  found=$(grep -oP "$2" "$1" | sort -u | paste -sd' ' || true)
  [[ $found == "$want" ]] && return 0
  echo "$1: '${found:-no version}' where PKGBUILD has '$want' (pattern: $2)" >&2
  bad=1
}

branding=iso/profile/airootfs/etc/calamares/branding/rescape/branding.desc
check "$branding" '^  version: "\K[^"]+'
check "$branding" '^  shortVersion: "\K[^"]+'
check site/index.html 'Early preview · version \K[0-9.]+[0-9]'
# The Raspberry Pi image is left out: it is published only after a trial on a Pi, so it may be of an older version.
check site/index.html 'releases/download/v\K[^/]+(?=/(SHA256SUMS|rescape-linux-[0-9.]+-x86_64))'
check site/index.html 'rescape-linux-\K[0-9.]+(?=-x86_64\.iso)'
[[ $bad -eq 0 ]] && echo "Every version is $want."
exit "$bad"
