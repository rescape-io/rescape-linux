#!/bin/bash
# Fails if Arch no longer has a package that the desktop, the installer image or rescape-setup needs. Runs anywhere with
# curl and tar; it reads only the package lists.
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")/.."
mirror=${MIRROR:-https://geo.mirror.pkgbuild.com}

# rescape-setup, iso/build.sh and the Ansible role install these by name; the rest of theirs is in packages.x86_64.
# The Ansible role (ansible/) installs audit, libpwquality, openssh and python.
# Rescape Guard installs clamav when someone asks for the scan.
wanted='archiso audit base-devel clamav libpwquality nvidia-open nvidia-open-lts openssh python vulkan-nouveau'
for file in PKGBUILD iso/calamares/PKGBUILD; do
  # shellcheck disable=SC2016
  deps=$(bash -euc 'depends=(); makedepends=(); _desktop=(); _guard=(); source "$1"
    echo "${depends[@]}" "${makedepends[@]}" "${_desktop[@]}" "${_guard[@]}"' _ "./$file")
  wanted+=" $deps"
done
wanted+=" $(grep -vE '^(#|$)' iso/profile/packages.x86_64 | paste -sd' ')"
wanted=$(tr -s ' ' '\n' <<<"$wanted" | sort -u)

dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
for repo in core extra; do
  curl -fsS --retry 3 --max-time 120 -o "$dir/$repo.db" "$mirror/$repo/os/x86_64/$repo.db"
  tar -tf "$dir/$repo.db" | sed -nE 's|^([^/]+)-[^-/]+-[^-/]+/$|\1|p' >>"$dir/names"
done
sort -u "$dir/names" >"$dir/have"
# Built here, not by Arch.
printf '%s\n' calamares rescape-guard rescape-linux >"$dir/ours"
missing=$(comm -23 <(echo "$wanted") "$dir/have" | comm -23 - "$dir/ours")
if [[ -n $missing ]]; then
  printf 'Not in Arch any more, or renamed:\n%s\n' "$missing" >&2
  exit 1
fi
echo "Arch has all $(wc -l <<<"$wanted") packages."
