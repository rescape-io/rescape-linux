#!/bin/bash
# Build the installer image: out/rescape-linux-<date>-x86_64.iso
set -euo pipefail

[[ $EUID -ne 0 ]] || { echo "run as a normal user; sudo is used where needed" >&2; exit 1; }
root=$(cd "$(dirname "$0")/.." && pwd)
work=${WORK:-/var/tmp/rescape-iso}
out=${OUT:-$root/out}

sudo pacman -S --needed --noconfirm archiso base-devel
sudo rm -rf "$work"
mkdir -p "$work"/{repo,build,profile} "$out"

# Calamares needs its build tools installed here; our own package only copies files.
(cd "$root/iso/calamares" && PKGDEST="$work/repo" BUILDDIR="$work/build" SRCDEST="$work/build" \
  makepkg --syncdeps --force --noconfirm)
(cd "$root" && PKGDEST="$work/repo" BUILDDIR="$work/build" makepkg --nodeps --force --noconfirm)
repo-add "$work/repo/rescape.db.tar.gz" "$work"/repo/*.pkg.tar.*

cp -a "$root/iso/profile/." "$work/profile/"
# pacman.conf for the build only: the installed system keeps Arch's own.
cp /usr/share/archiso/configs/releng/pacman.conf "$work/profile/pacman.conf"
printf '\n[rescape]\nSigLevel = Optional TrustAll\nServer = file://%s\n' "$work/repo" >>"$work/profile/pacman.conf"
branding=$work/profile/airootfs/etc/calamares/branding/rescape
cp "$root"/files/brand/rescape-icon-dark.svg "$root"/files/brand/rescape-wordmark-dark.svg "$branding/"

sudo mkarchiso -v -r -w "$work/mkarchiso" -o "$out" "$work/profile"
sudo chown "$(id -u):$(id -g)" "$out"/*.iso
# For updating an installed system: sudo pacman -U <file>.
cp "$work"/repo/rescape-linux-*.pkg.tar.* "$out/"
ls -lh "$out"
