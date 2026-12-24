#!/bin/bash
# Install the pandoc that builds the website on a GitHub runner, which has none. Change the version and hash together.
set -euo pipefail

version=3.15
sha256=8cb01c687bb34322bbd52e8f159ef91132cba729030f047ffcb4a9cc8b2f35e4
deb=$(mktemp --suffix=.deb)
curl -fsSL --retry 3 --max-time 300 -o "$deb" \
  "https://github.com/jgm/pandoc/releases/download/$version/pandoc-$version-1-amd64.deb"
echo "$sha256  $deb" | sha256sum -c -
sudo dpkg -i "$deb"
