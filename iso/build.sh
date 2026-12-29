#!/bin/bash
# Build the installer image: out/rescape-linux-<version>-x86_64.iso
set -euo pipefail

[[ $EUID -ne 0 ]] || { echo "run as a normal user; sudo is used where needed" >&2; exit 1; }
root=$(cd "$(dirname "$0")/.." && pwd)
work_base=${WORK:-/var/tmp}
out=${OUT:-$root/out}

sudo pacman -S --needed --noconfirm archiso base-devel sbsigntools
work=$(mktemp -d "$work_base/rescape-iso.XXXXXX")
trap 'sudo rm -rf "$work"' EXIT
mkdir -p "$work"/{repo,build,profile,out} "$out"

# Calamares needs its build tools installed here; our own package only copies files.
(cd "$root/iso/calamares" && PKGDEST="$work/repo" BUILDDIR="$work/build" SRCDEST="$work/build" \
  makepkg --syncdeps --force --noconfirm)
(cd "$root" && PKGDEST="$work/repo" BUILDDIR="$work/build" makepkg --nodeps --force --noconfirm)
repo-add "$work/repo/rescape.db.tar.gz" "$work"/repo/*.pkg.tar.*

cp -a "$root/iso/profile/." "$work/profile/"
# pacman.conf for the build only: the installed system keeps Arch's own.
cp /usr/share/archiso/configs/releng/pacman.conf "$work/profile/pacman.conf"
# Leave manuals for programmers off the image.
sed -i '/^\[options\]/a NoExtract = usr/share/doc/* usr/share/gtk-doc/*' "$work/profile/pacman.conf"
printf '\n[rescape]\nSigLevel = Optional TrustAll\nServer = file://%s\n' "$work/repo" >>"$work/profile/pacman.conf"
branding=$work/profile/airootfs/etc/calamares/branding/rescape
cp "$root"/files/brand/rescape-icon-dark.svg "$root"/files/brand/rescape-wordmark-dark.svg "$branding/"

# An earlier build of the same version may be cached, and would not match.
sudo rm -f /var/cache/pacman/pkg/rescape-{linux,guard,secureboot}-*
sudo mkarchiso -v -r -w "$work/mkarchiso" -o "$work/out" "$work/profile"
# Named after the version, as the website links it.
version=$(sed -n 's/^pkgver=//p' "$root/PKGBUILD")
sudo chown "$(id -u):$(id -g)" "$work"/out/*.iso
bsdtar -xf "$work"/repo/rescape-secureboot-*.pkg.tar.* -C "$work/build" usr/lib/rescape-secureboot
"$root/iso/secure-boot.sh" "$work"/out/*.iso "$work/build/usr/lib/rescape-secureboot"
mv "$work"/out/*.iso "$out/rescape-linux-$version-x86_64.iso"
# For updating an installed system: sudo pacman -U <files>.
cp "$work"/repo/rescape-{linux,guard,secureboot}-*.pkg.tar.* "$out/"
(cd "$out" && sha256sum rescape-linux-*.iso rescape-{linux,guard,secureboot}-*.pkg.tar.* >SHA256SUMS)
ls -lh "$out"
