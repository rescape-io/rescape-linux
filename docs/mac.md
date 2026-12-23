# MacBook Air M1

Research from 2026-12-23. **Nothing here has been run**, neither on the Air nor in the VM.

The Air runs [Asahi Alarm](https://asahi-alarm.org/) (Arch Linux ARM for Apple Silicon), **Minimal (BTRFS)**, next to
macOS. The `PKGBUILD` is the same as on a PC. The Asahi packages belong to the base system and are not in `depends`.

## What will not work

External monitors (USB-C DisplayPort is still [in progress](https://asahilinux.org/docs/platform/feature-support/m1/))
and Touch ID. DRM streaming in Flatpak Firefox is untried and likely not to work.

## Rehearse in a VM on an Apple Silicon Mac

This tests the software, not the Air: Asahi's kernel and boot chain, Apple graphics, sound, camera, Wi-Fi, battery,
sleep, 16K memory pages and dual boot are all left out.

### The VM

Free 30 GB of disk first. In [UTM](https://docs.getutm.app/guest-support/linux/): **Virtualize** (not Emulate), Linux,
UEFI boot, secure boot off, 6144 MB, 4 cores, 30 GB virtio disk, shared network, display card `virtio-gpu-gl-pci`.
Boot the Alpine Linux "virt" aarch64 ISO, used only to lay out the disk.

### Install, laid out like the Air

btrfs with `@` and `@home`, the EFI partition at `/boot/efi`, GRUB and NetworkManager. In the Alpine console, as `root`:

```sh
setup-interfaces -a && rc-service networking start
setup-apkrepos -c -1
apk add libarchive-tools parted dosfstools btrfs-progs arch-install-scripts curl gnupg
modprobe vfat btrfs

# Erases the VM's disk. Check with lsblk that /dev/vda is the empty 30 GB one.
parted -s /dev/vda mklabel gpt mkpart esp fat32 1MiB 1GiB set 1 esp on mkpart root btrfs 1GiB 100%
mkfs.fat -F32 /dev/vda1 && mkfs.btrfs -f /dev/vda2
mount /dev/vda2 /mnt && btrfs subvolume create /mnt/@ && btrfs subvolume create /mnt/@home && umount /mnt
mount -o compress=zstd:1,subvol=@ /dev/vda2 /mnt
mkdir -p /mnt/home /mnt/boot/efi
mount -o compress=zstd:1,subvol=@home /dev/vda2 /mnt/home
mount /dev/vda1 /mnt/boot/efi

cd /mnt && curl -LO http://os.archlinuxarm.org/os/ArchLinuxARM-aarch64-latest.tar.gz
curl -LO http://os.archlinuxarm.org/os/ArchLinuxARM-aarch64-latest.tar.gz.sig
# The download is plain HTTP, so it is unpacked only if the signature checks out. The key ID is from
# https://archlinuxarm.org/about/downloads
gpg --keyserver hkps://keyserver.ubuntu.com --recv-keys 68B3537F39A313B3E574D06777193F152BDBE6A6
gpg --verify ArchLinuxARM-aarch64-latest.tar.gz.sig ArchLinuxARM-aarch64-latest.tar.gz &&
  bsdtar -xpf ArchLinuxARM-aarch64-latest.tar.gz -C /mnt && rm ArchLinuxARM-aarch64-latest.tar.gz*
genfstab -U /mnt > /mnt/etc/fstab
arch-chroot /mnt
```

Inside the chroot:

```sh
passwd root && passwd alarm
usermod -aG wheel alarm
pacman-key --init && pacman-key --populate archlinuxarm
pacman -Syu --noconfirm linux-aarch64 grub btrfs-progs networkmanager sudo base-devel git
# A busybox initramfs, as on Asahi Alarm.
sed -i 's/^HOOKS=.*/HOOKS=(base udev autodetect microcode modconf kms keyboard keymap consolefont block filesystems fsck)/' \
  /etc/mkinitcpio.conf
mkinitcpio -P
grub-install --target=arm64-efi --efi-directory=/boot/efi --removable
grub-mkconfig -o /boot/grub/grub.cfg
grep -E '^\s+linux\s' /boot/grub/grub.cfg
systemctl disable sshd systemd-networkd.service systemd-networkd.socket
systemctl enable NetworkManager
echo '%wheel ALL=(ALL:ALL) ALL' > /etc/sudoers.d/wheel
```

If the `grep` prints nothing, GRUB did not find the Arch Linux ARM kernel. Add an entry by hand:

```sh
uuid=$(findmnt -no UUID /)
cat >>/etc/grub.d/40_custom <<EOF
menuentry 'Arch Linux ARM' {
  search --no-floppy --fs-uuid --set=root $uuid
  linux /@/boot/Image root=UUID=$uuid rootflags=subvol=@ rw
  initrd /@/boot/initramfs-linux.img
}
EOF
grub-mkconfig -o /boot/grub/grub.cfg
```

Run `exit`, `poweroff`, remove the ISO and start the VM.

### Rescape

Log in as `alarm`, clone this repository and follow [install.md](install.md). The clone holds committed work only.
Set the display to 2560x1600 to judge the layout and the login screen at the Air's resolution.

To try booting a snapshot, add `grub-btrfs-overlayfs` at the end of `HOOKS` in `/etc/mkinitcpio.conf`, run
`sudo mkinitcpio -P`, make a snapshot, run `sudo grub-mkconfig -o /boot/grub/grub.cfg` and pick it in the menu. Only
snapshots made after the hook was added can use it. Whether `grub-btrfs` finds the Arch Linux ARM kernel is unknown.

## Install on the Air

The Linux side is not encrypted. Keep nothing sensitive on it.

1. In macOS: make a Time Machine backup, update to macOS 13.5 or later, check the used space.
2. Read the [installer bootstrap script](https://asahi-alarm.org/installer-bootstrap.sh), then run it. It runs with
   admin rights, resizes the disk, sends usage statistics to Asahi and checks no signature on what it downloads.

   ```sh
   curl https://asahi-alarm.org/installer-bootstrap.sh | sh
   ```

   Pick **Asahi Alarm Minimal (BTRFS)** and follow its shutdown and recovery steps exactly. For a 256 GB SSD:

   | Question | Answer |
   |---|---|
   | New size for your existing partition | `180GB` |
   | Space for the new OS | `max` (about 70 GB) |

   The installer keeps 38 GB free for macOS, so this needs macOS to use about 140 GB or less. If it uses up to 160 GB,
   answer `200GB`.
3. First boot, at the console. The logins are `root`/`root` and `alarm`/`alarm`, and SSH may be on: change both
   passwords and turn SSH off before connecting. Then make your own user.

   ```sh
   passwd root && passwd alarm
   systemctl disable --now sshd
   useradd -m -G wheel <name> && passwd <name>
   echo '%wheel ALL=(ALL:ALL) ALL' > /etc/sudoers.d/wheel
   nmcli device wifi connect <SSID> --ask
   ```

4. Update, and add the Asahi desktop packages (speaker tuning and protection, Mesa):

   ```sh
   pacman -Syu
   pacman -S --needed asahi-desktop-meta base-devel git
   ```

5. Log in as your user. Make a new SSH key, add it to Forgejo, and clone this repository (LAN or Tailscale).
6. Keep a copy of the boot menu, then follow [install.md](install.md). `rescape-setup` rewrites it.

   ```sh
   sudo cp /boot/grub/grub.cfg /boot/grub/grub.cfg.before-rescape
   ```

## Likely fixes

Make each only after seeing the problem.

| Problem | Try |
|---|---|
| Desktop too small | `~/.config/kanshi/config` with the output's scale (`man 5 kanshi`); `rescape-displays.service` starts it |
| Login screen too small | Not known. `cage` documents no scale option |
| Snapshot does not boot from GRUB | The `grub-btrfs-overlayfs` hook, as above |
| No battery indicator | `xfce4-power-manager`, with its brightness-key handling off |
| Touchpad scrolls the wrong way | `natural_scroll` in `wayfire.ini`, `naturalScroll` in the Labwc `rc.xml` |
| No Print Screen key | A full-screenshot shortcut on `Super+Shift+3` |

## Check on the Air

Record the results in [testing.md](testing.md).

- Log in at the login screen with a password. Lock, unlock, close the lid and resume.
- Panel, Start menu, overview, light and dark, blur and animations.
- Speakers (check `speakersafetyd` is running first), microphone, camera, Wi-Fi, Bluetooth.
- Brightness and volume keys, battery reading, overnight drain.
- Firefox and Text Editor open, draw images and save a file.
- After a kernel update it still boots. A snapshot can be undone, and booted from GRUB.
- macOS still starts.

## Remove it

Set macOS as the startup disk, then follow Asahi's
[partitioning cheatsheet](https://asahilinux.org/docs/sw/partitioning-cheatsheet/). Never delete
`Apple_APFS_Recovery`, and do not use Disk Utility for this.
