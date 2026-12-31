#!/bin/bash
# Sign a build and publish it as an update: tools/publish.sh [folder, default out/arch]
# Run it where the signing key is; it asks for the passphrase. Needs gpg and gh. See docs/release.md.
set -euo pipefail
cd "$(dirname "$0")/.."
dir=${1:-out/arch}
repo=rescape-io/rescape-linux
tag=arch

die() { echo "$*" >&2; exit 1; }
key=$(cut -d: -f1 files/keyring/rescape-trusted)
version=$(sed -n 's/^pkgver=//p' PKGBUILD)-$(sed -n 's/^pkgrel=//p' PKGBUILD)
names=(rescape-linux rescape-guard rescape-secureboot)
packages=("${names[@]/%/-$version-any.pkg.tar.zst}")
[[ -f $dir/rescape.db ]] || die "$dir needs rescape.db: run tools/build-repo.sh on Arch"
# sha256sum is in coreutils; an older Mac only has shasum.
sha256=(sha256sum)
command -v sha256sum >/dev/null || sha256=(shasum -a 256)
for name in "${names[@]}"; do
  package=$name-$version-any.pkg.tar.zst
  [[ -f $dir/$package ]] || die "$dir needs $package: run tools/build-repo.sh on Arch"
  tar -tf "$dir/rescape.db" | grep -qx "$name-$version/desc" || die "rescape.db does not list $name $version"
  hash=$("${sha256[@]}" "$dir/$package" | cut -d' ' -f1)
  tar -xOf "$dir/rescape.db" "$name-$version/desc" | grep -qx "$hash" || die "rescape.db lists a different $package"
done
gpg --list-secret-keys "$key" >/dev/null 2>&1 || die "the signing key $key is not on this computer"

published=$(gh release view "$tag" --repo "$repo" --json assets --jq '.assets[].name') || \
  die "no release '$tag' in $repo: see docs/release.md"
# A computer that already has this version would never fetch the changed one.
for package in "${packages[@]}"; do
  if grep -qx "$package" <<<"$published"; then die "$package is already published: raise pkgver or pkgrel"; fi
done

GPG_TTY=$(tty) || true
export GPG_TTY
for file in "${packages[@]}" rescape.db; do
  rm -f "$dir/$file.sig"
  gpg --local-user "$key" --output "$dir/$file.sig" --detach-sign "$dir/$file"
  # Check with only the key that computers get, as they will.
  gpgv --keyring "$PWD/files/keyring/rescape.gpg" "$dir/$file.sig" "$dir/$file"
done

read -r -p "Publish $version to $repo, for everyone? [y/N] " answer
[[ $answer == [yY] ]] || die "not published"
# The list goes last, so it never names a package that is not there yet.
for package in "${packages[@]}"; do
  gh release upload "$tag" --repo "$repo" "$dir/$package" "$dir/$package.sig"
done
gh release upload "$tag" --repo "$repo" --clobber "$dir/rescape.db" "$dir/rescape.db.sig"
# As a computer without a login sees it.
url=$(sed -n 's/^Server = //p' files/pacman/rescape.conf)
check=$(mktemp -d)
trap 'rm -rf "$check"' EXIT
for file in "${packages[@]}" "${packages[@]/%/.sig}" rescape.db rescape.db.sig; do
  curl -fsSL --retry 5 --max-time 120 -o "$check/$file" "$url/$file" || die "uploaded, but $url/$file cannot be downloaded: is the repository public?"
  cmp -s "$dir/$file" "$check/$file" || die "uploaded, but $url/$file is not the file from $dir; try again in a minute"
done
echo "Published $version."
