#!/bin/bash
# Build the Raspberry Pi SD card image: out/rescape-linux-<version>-raspberrypi.img.xz
# Needs Arch Linux ARM on aarch64 with sudo and about 15 GB free.
set -euo pipefail

[[ $EUID -ne 0 ]] || { echo "run as a normal user; sudo is used where needed" >&2; exit 1; }
# shellcheck disable=SC1091
[[ $(uname -m) == aarch64 && $(. /etc/os-release && echo "$ID") == archarm ]] || {
  echo "this needs Arch Linux ARM on aarch64" >&2
  exit 1
}
root=$(cd "$(dirname "$0")/.." && pwd)
work_base=${WORK:-/var/tmp}
out=${OUT:-$root/out}
size=${SIZE:-8G}

sudo pacman -S --needed --noconfirm arch-install-scripts base-devel dosfstools btrfs-progs
work=$(mktemp -d "$work_base/rescape-pi.XXXXXX")
mnt=$work/mnt
loop=""
cleanup() {
  if mountpoint -q "$mnt"; then
    sudo umount -R "$mnt" || { echo "still mounted: $mnt; not removing $work" >&2; return; }
  fi
  [[ -z $loop ]] || sudo losetup -d "$loop" || true
  sudo rm -rf --one-file-system "$work"
}
trap cleanup EXIT
mkdir -p "$work"/{repo,build} "$mnt" "$out"

(cd "$root" && PKGDEST="$work/repo" BUILDDIR="$work/build" makepkg --nodeps --force --noconfirm)
repo-add "$work/repo/rescape.db.tar.gz" "$work"/repo/rescape-*.pkg.tar.*
cp "$root/pi/pacman.conf" "$work/pacman.conf"
printf '\n[rescape]\nSigLevel = Optional TrustAll\nServer = file://%s\n' "$work/repo" >>"$work/pacman.conf"

# MBR, which every Pi's firmware reads: a FAT partition for the firmware and kernel, then btrfs.
truncate -s "$size" "$work/image"
printf 'label: dos\nstart=2048, size=1GiB, type=c, bootable\ntype=83\n' | sfdisk -q "$work/image"
loop=$(sudo losetup --find --show --partscan "$work/image")
sudo mkfs.fat -F32 -n BOOT "${loop}p1"
sudo mkfs.btrfs -q -L rescape "${loop}p2"

# The same subvolumes and options as the PC installer (iso/profile/airootfs/etc/calamares/modules/mount.conf).
options=noatime,compress=zstd:1
subvolumes=(@:/ @home:/home @pkg:/var/cache/pacman/pkg @log:/var/log)
sudo mount "${loop}p2" "$mnt"
for entry in "${subvolumes[@]}"; do
  sudo btrfs -q subvolume create "$mnt/${entry%%:*}"
done
sudo umount "$mnt"
for entry in "${subvolumes[@]}"; do
  sudo mount --mkdir -o "$options,subvol=/${entry%%:*}" "${loop}p2" "$mnt${entry#*:}"
done
sudo mount --mkdir -o umask=0077 "${loop}p1" "$mnt/boot"

mapfile -t packages < <(grep -vE '^(#|$)' "$root/pi/packages")
# An earlier build of the same version may be cached, and would not match.
sudo rm -f /var/cache/pacman/pkg/rescape-{linux,guard,secureboot}-*
# -c keeps downloads on this machine, not in the image; -G and -M leave our keys and mirror list out of it.
sudo pacstrap -C "$work/pacman.conf" -c -G -M "$mnt" "${packages[@]}"

# Undoing the first kernel update needs the old packages, so these stay in the image's cache.
for package in linux-rpi raspberrypi-bootloader firmware-raspberrypi; do
  installed=$(sudo arch-chroot "$mnt" pacman -Q "$package" | cut -d' ' -f2)
  sudo cp "/var/cache/pacman/pkg/$package-$installed"-*.pkg.tar.* "$mnt/var/cache/pacman/pkg/"
done

# Our own files are root's, whoever owns the checkout.
sudo cp -R --no-preserve=ownership "$root/pi/rootfs/." "$mnt/"
sudo chmod 440 "$mnt/etc/sudoers.d/wheel"
sudo chmod 755 "$mnt/usr/local/lib/rescape-pi/first-start"
# Only our first start asks questions.
sudo ln -sf /dev/null "$mnt/etc/systemd/system/systemd-firstboot.service"

disk_id=$(sudo blkid -s PTUUID -o value "$loop")
{
  for entry in "${subvolumes[@]}"; do
    echo "PARTUUID=$disk_id-02 ${entry#*:} btrfs $options,subvol=/${entry%%:*} 0 0"
  done
  echo "PARTUUID=$disk_id-01 /boot vfat defaults,umask=0077 0 2"
} | sudo tee "$mnt/etc/fstab" >/dev/null
echo "root=PARTUUID=$disk_id-02 rootfstype=btrfs rootflags=subvol=/@ rw rootwait console=serial0,115200 console=tty1 fsck.repair=yes quiet" |
  sudo tee "$mnt/boot/cmdline.txt" >/dev/null

echo 'en_US.UTF-8 UTF-8' | sudo tee -a "$mnt/etc/locale.gen" >/dev/null
echo 'LANG=en_US.UTF-8' | sudo tee "$mnt/etc/locale.conf" >/dev/null
sudo arch-chroot "$mnt" locale-gen

# rescape-setup trusts our signing key, which needs a keyring. It is removed again below.
sudo arch-chroot "$mnt" pacman-key --init
sudo arch-chroot "$mnt" pacman-key --populate archlinuxarm
sudo arch-chroot "$mnt" rescape-setup --offline
sudo arch-chroot "$mnt" systemctl enable rescape-first-start.service
sudo arch-chroot "$mnt" mkinitcpio -P
sudo arch-chroot "$mnt" passwd --lock root
sudo arch-chroot "$mnt" gpgconf --homedir /etc/pacman.d/gnupg --kill all

# Nothing secret or unique to this build may be left: each computer makes its own.
sudo rm -rf "$mnt/etc/pacman.d/gnupg" "$mnt/var/lib/systemd/random-seed"
sudo find "$mnt/var/log" -type f -delete
# Empty, not missing: a missing one makes systemd reset which services are enabled.
sudo truncate -s 0 "$mnt/etc/machine-id"
# A Pi has no clock; systemd starts from this file's time instead of an older one.
sudo mkdir -p "$mnt/var/lib/systemd/timesync"
sudo touch "$mnt/var/lib/systemd/timesync/clock"

# Freed blocks become holes, so they compress to nothing.
sudo fstrim "$mnt"
sudo fstrim "$mnt/boot"
sudo umount -R "$mnt"
sudo losetup -d "$loop"
loop=""

version=$(sed -n 's/^pkgver=//p' "$root/PKGBUILD")
image=rescape-linux-$version-raspberrypi.img.xz
xz -T4 -6 -c "$work/image" >"$out/$image"
# GitHub takes files up to 2 GiB.
(($(stat -c %s "$out/$image") < 2147483648)) || { echo "$image is over 2 GiB" >&2; exit 1; }
(cd "$out" && sha256sum "$image" >"$image.sha256")
ls -lh "$out"
