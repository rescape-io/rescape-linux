#!/bin/bash
# Fails if Arch, or Arch Linux ARM, no longer has a package that the desktop, the installer images or rescape-setup
# need. Runs anywhere with curl and tar; it reads only the package lists.
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")/.."
mirror=${MIRROR:-https://geo.mirror.pkgbuild.com}
arm_mirror=${ARM_MIRROR:-http://mirror.archlinuxarm.org}

dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT

# The dependencies and build dependencies of the given PKGBUILDs.
deps() {
  local file
  for file in "$@"; do
    # shellcheck disable=SC2016
    bash -euc 'depends=(); makedepends=(); _desktop=(); _guard=(); source "$1"
      echo ${depends[@]+"${depends[@]}"} ${makedepends[@]+"${makedepends[@]}"} \
        ${_desktop[@]+"${_desktop[@]}"} ${_guard[@]+"${_guard[@]}"}' _ "./$file"
  done
}

listed() { grep -vE '^(#|$)' "$1"; }

# check <name> <URL of a repository, with @ for its name> <repositories> <wanted packages>
check() {
  local name=$1 url=$2 repo missing wanted
  wanted=$(tr -s ' ' '\n' <<<"$4" | grep . | sort -u)
  : >"$dir/names"
  for repo in $3; do
    curl -fsSL --retry 3 --max-time 120 -o "$dir/$repo.db" "${url//@/$repo}/$repo.db"
    tar -tf "$dir/$repo.db" | sed -nE 's|^([^/]+)-[^-/]+-[^-/]+/$|\1|p' >>"$dir/names"
  done
  sort -u "$dir/names" >"$dir/have"
  # Built here, not by Arch.
  printf '%s\n' calamares rescape-guard rescape-linux rescape-secureboot >"$dir/ours"
  missing=$(comm -23 <(echo "$wanted") "$dir/have" | comm -23 - "$dir/ours")
  if [[ -n $missing ]]; then
    printf 'Not in %s any more, or renamed:\n%s\n' "$name" "$missing" >&2
    return 1
  fi
  echo "$name has all $(wc -l <<<"$wanted" | tr -d ' ') packages."
}

# rescape-setup, the image builds and the Ansible role install some by name; the rest of theirs is in the package
# lists. The Ansible role (ansible/) installs audit, libpwquality, openssh and python.
# Rescape Guard installs clamav when someone asks for the scan.
check Arch "$mirror/@/os/x86_64" 'core extra' "archiso audit base-devel clamav libpwquality nvidia-open nvidia-open-lts
  openssh python vulkan-nouveau
  $(deps PKGBUILD iso/calamares/PKGBUILD) $(listed iso/profile/packages.x86_64 | paste -sd' ' -)"
check 'Arch Linux ARM' "$arm_mirror/aarch64/@" 'core extra alarm' "arch-install-scripts base-devel clamav
  $(deps PKGBUILD) $(listed pi/packages | paste -sd' ' -)"
