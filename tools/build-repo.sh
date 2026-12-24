#!/bin/bash
# Build the package and its package list into out/arch, for tools/publish.sh to sign. Needs an Arch machine; it never
# sees the signing key.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out=$root/out/arch
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT

rm -rf "$out"
mkdir -p "$out"
(cd "$root" && PKGDEST="$out" BUILDDIR="$build" makepkg --nodeps --force --noconfirm)
repo-add "$build/rescape.db.tar.gz" "$out"/rescape-linux-*.pkg.tar.zst
# A plain file: a release cannot hold the link that repo-add makes.
cp "$build/rescape.db.tar.gz" "$out/rescape.db"
ls -l "$out"
