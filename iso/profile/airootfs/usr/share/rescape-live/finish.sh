#!/bin/bash
# Runs once inside the installed system, before its initramfs is built: remove what only the live image needs.
set -euo pipefail
shopt -s nullglob
trap 'gpgconf --homedir /etc/pacman.d/gnupg --kill all 2>/dev/null || true' EXIT

rm -rf /etc/greetd/live.toml /etc/systemd/system/greetd.service.d/live.conf \
  /etc/systemd/system/rescape-live.service /etc/sysusers.d/rescape-live.conf /etc/tmpfiles.d/rescape-live.conf \
  /etc/sudoers.d/rescape-live /etc/systemd/user/rescape-idle.service \
  /etc/systemd/user/rescape-power.service /etc/systemd/logind.conf.d/live.conf /etc/mkinitcpio.conf.d/archiso.conf \
  /usr/local/bin/rescape-install /usr/local/bin/rescape-lock /usr/local/bin/rescape-restart \
  /usr/local/share/applications/calamares.desktop \
  /etc/systemd/system/systemd-firstboot.service
# The image build already created the live user from its sysusers file.
if id live >/dev/null 2>&1; then
  userdel live
  rm -rf /home/live /var/spool/mail/live
fi
# Remove live user remnants from account backup files created during image build.
for f in /etc/passwd- /etc/shadow- /etc/group- /etc/gshadow-; do
  if [[ -f $f ]]; then sed -i '/^live:/d' "$f"; fi
done
pacman -Rns --noconfirm calamares mkinitcpio-archiso
rm -rf /etc/calamares

# The image carries no kernel in /boot and no usable pacman keyring or mirror.
kernels=(/usr/lib/modules/*/vmlinuz)
[[ ${#kernels[@]} -eq 1 ]] || { echo "expected one kernel, found ${#kernels[@]}" >&2; exit 1; }
# Copying the image leaves holes in the kernel file, and GRUB cannot read a btrfs file that ends in one. pacman's
# hooks copy this file to /boot again later, so rewrite the source as well.
cp --reflink=never --sparse=never --preserve=mode,timestamps "${kernels[0]}" "${kernels[0]}.full"
mv "${kernels[0]}.full" "${kernels[0]}"
cp --reflink=never --sparse=never "${kernels[0]}" /boot/vmlinuz-linux-lts
chmod 644 /boot/vmlinuz-linux-lts
pacman-key --init
pacman-key --populate archlinux
gpgconf --homedir /etc/pacman.d/gnupg --kill all
cat >/etc/pacman.d/mirrorlist <<'EOF'
Server = https://geo.mirror.pkgbuild.com/$repo/os/$arch
Server = https://mirrors.edge.kernel.org/archlinux/$repo/os/$arch
EOF

# The boot loader is installed after this, but rescape-setup only sets up snapshot menus if GRUB is there.
mkdir -p /boot/grub
# The boot menu reads "Rescape Linux": GRUB adds the second word itself.
sed -i 's/^GRUB_DISTRIBUTOR=.*/GRUB_DISTRIBUTOR="Rescape"/' /etc/default/grub
rescape-setup --offline
rm -rf /usr/share/rescape-live
