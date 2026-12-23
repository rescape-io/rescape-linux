#!/bin/bash
# Build the website: site/build.sh <output folder>. The landing page is static; docs/*.md become pages beside it.
# Needs pandoc.
set -euo pipefail

out=${1:?usage: site/build.sh <output folder>}
site=$(cd "$(dirname "$0")" && pwd)

mkdir -p "$out/assets" "$out/docs"
cp "$site"/index.html "$site"/styles.css "$site"/main.js "$site"/theme.js "$out/"
cp "$site"/assets/* "$out/assets/"
for doc in "$site"/../docs/*.md; do
  name=$(basename "$doc" .md)
  title=$(sed -n 's/^# //p' "$doc" | head -1)
  pandoc "$doc" --from gfm --to html5 --standalone --no-highlight --template "$site/doc.html" --lua-filter "$site/links.lua" \
    --metadata pagetitle="${title:-$name}" --output "$out/docs/$name.html"
done
