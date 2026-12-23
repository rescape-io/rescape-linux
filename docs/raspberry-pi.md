# Raspberry Pi 4

Research from 2026-12-23 for a Pi 4 with 4 GB. **Nothing here has been run on a Pi.**

## Recommendation

Try **Arch Linux ARM (aarch64)** with the existing package. It is a short experiment, and it keeps one code base.
Decide about supporting the Pi only after Wayfire has been used on the board.

## Base

| | Arch Linux ARM | Raspberry Pi OS (Trixie) |
|---|---|---|
| Wayfire | 0.11.0, same as x86_64 | Not shipped as the desktop; Debian trixie has 0.9.0 |
| Compositor its maker supports | None in particular | Labwc |
| Our package | Same `PKGBUILD` | Needs a Debian package and other dependency names |
| Upkeep | Volunteer project, separate from Arch | Backed by Raspberry Pi |

Raspberry Pi moved from Wayfire to [Labwc](https://www.tomshardware.com/raspberry-pi/latest-raspberry-pi-os-moves-the-desktop-over-to-wayland)
in 2024 because Wayfire did not run well enough on older boards. That is the main risk for Wayfire here.

If Wayfire is too slow, the choices are Arch Linux ARM with our Labwc session, or Raspberry Pi OS with Labwc and our
look. Both lose blur and animations.

## Packages

All the `PKGBUILD` dependencies looked up on [Arch Linux ARM](https://archlinuxarm.org/packages) are there for
aarch64 (or `any`): the compositors, the Xfce panel and plugins, the greeter, the lock screen, Mesa and the tools.
`wayfire` 0.11.0 and `labwc` 0.20.3 match the x86_64 versions. This checks that the packages exist, not that they
install together or run. Flathub has Firefox and Text Editor for aarch64.

## Seen on aarch64 in the Mac rehearsal

On 2026-12-23 the package was tried on Arch Linux ARM in a VM on an M4 ([mac.md](mac.md)): generic aarch64 tarball,
kernel `linux-aarch64` 7.4.0, btrfs and GRUB. It was not a Pi and not these Pi steps.

| Finding | What it means for the Pi |
|---|---|
| The package built, installed and `rescape-setup` ran with no change | The dependencies install together on aarch64 |
| The login screen, the Wayfire desktop and Flathub Firefox showed on virtual graphics | Says nothing about the Pi's graphics or speed |
| The tarball enables `systemd-networkd` and `sshd` | Deal with both, as below |
| At 2560x1600 the desktop was small; scale 1.6 in `~/.config/kanshi/config` applied | Likely useful at 4K |
| GRUB snapshot entries need a kernel named to match its initramfs | Nothing, unless the Pi ever boots through GRUB |

## Kernel

| Package | Version | Note |
|---|---|---|
| `linux-aarch64` | 7.4 | Mainline with U-Boot; what the [install page](https://archlinuxarm.org/platforms/armv8/broadcom/raspberry-pi-4) sets up |
| `linux-rpi` | 6.18.70 | Raspberry Pi's kernel. Same long-term series that was tested on x86_64 |

Start with `linux-rpi`.

## What differs from a PC

| Area | On the Pi | Change needed |
|---|---|---|
| Network | The generic tarball uses `systemd-networkd` and the Pi 4 one is expected to. `rescape-setup` then leaves NetworkManager off and the Wi-Fi tray icon does nothing | Yes: switch to NetworkManager by hand, or teach `rescape-setup` to |
| Undo | Stock root is ext4: no snapshots. On btrfs, `snapper undochange` works from a running system, but there is no GRUB menu to boot a snapshot | Decide whether that is enough |
| Kernel | `rescape-setup` adds `linux-lts` only on x86_64 | No |
| Installer | Calamares and archiso do not apply; a Pi needs its own SD image | Later, if supported |
| First boot | The image has well-known default passwords (`root`/`root`, `alarm`/`alarm`) and SSH | Change both first; turn `sshd` off if you do not need it |

## Unknown until tried

- Whether blur and animations are smooth, above all at 4K.
- Video playback in Firefox. Hardware decoding should not be assumed.
- Memory use. 4 GB is expected to be enough but has not been measured.
- Password login, lock screen, sound over HDMI, Bluetooth, two monitors.
- The Start menu, themes, Text Editor and the Labwc session on aarch64: not tried in the Mac rehearsal either.

## Test plan

1. Use a spare SD card or USB SSD (the SSD is faster), and a 3 A power supply.
2. Install by the Arch Linux ARM Pi 4 page, AArch64 tarball. Change the `root` and `alarm` passwords.
3. `pacman-key --init && pacman-key --populate archlinuxarm`, update, install `linux-rpi`, `base-devel` and `git`.
4. Switch networking to NetworkManager.
5. Follow [install.md](install.md). If everything is too small, put `profile { output HDMI-A-1 scale 1.5 }`, one item
   per line, in `~/.config/kanshi/config`; check the output's name with `wlr-randr`.
6. Judge in this order: does Wayfire start; is opening, moving and switching windows smooth at your screen's
   resolution; does 1080p video play; memory used at idle and with Firefox open. Then compare with the Labwc session.

## Rehearsal in a VM on an Apple Silicon Mac

An aarch64 VM in [UTM](https://docs.getutm.app/guest-support/linux/) runs at near native speed on the M4.
**These steps have not been run as written.** The btrfs and GRUB
variant in [mac.md](mac.md) has.

It can show whether the package builds and installs on Arch Linux ARM, whether `rescape-setup` works, the login
screen and session, and the networking problem above. It cannot show the Pi's kernel, firmware, graphics, video,
Wi-Fi or speed.

### The VM

UTM, **Virtualize** (not Emulate), Linux, UEFI boot. 4096 MB, 4 cores, 30 GB virtio disk, shared network, display
card `virtio-gpu-gl-pci`. Boot it from the Alpine Linux "virt" aarch64 ISO, used only to lay out the disk. Turn
secure boot off if UTM has turned it on.

### Install

Arch Linux ARM has no ISO: the [generic aarch64 tarball](https://archlinuxarm.org/platforms/armv8/generic) is
unpacked by hand. In the Alpine console, as `root`:

```sh
setup-interfaces -a && rc-service networking start
setup-apkrepos -c -1
apk add libarchive-tools parted dosfstools e2fsprogs arch-install-scripts findmnt curl gnupg
modprobe vfat ext4

# Erases the VM's disk. Check with lsblk that /dev/vda is the empty 30 GB one.
parted -s /dev/vda mklabel gpt mkpart esp fat32 1MiB 1GiB set 1 esp on mkpart root ext4 1GiB 100%
mkfs.fat -F32 /dev/vda1 && mkfs.ext4 /dev/vda2
mount /dev/vda2 /mnt && mkdir /mnt/boot && mount /dev/vda1 /mnt/boot

cd /mnt && curl -LO http://os.archlinuxarm.org/os/ArchLinuxARM-aarch64-latest.tar.gz
curl -LO http://os.archlinuxarm.org/os/ArchLinuxARM-aarch64-latest.tar.gz.sig
# The download is plain HTTP, so it is unpacked only if the signature checks out. The key ID is from
# https://archlinuxarm.org/about/downloads
gpg --keyserver hkps://keyserver.ubuntu.com --recv-keys 68B3537F39A313B3E574D06777193F152BDBE6A6
gpg --verify ArchLinuxARM-aarch64-latest.tar.gz.sig ArchLinuxARM-aarch64-latest.tar.gz &&
  bsdtar -xpf ArchLinuxARM-aarch64-latest.tar.gz -C /mnt && rm ArchLinuxARM-aarch64-latest.tar.gz*
genfstab -U /mnt > /mnt/etc/fstab
# The image's resolv.conf is a link to a file that does not exist yet, which stops arch-chroot. It is put back below.
mv /mnt/etc/resolv.conf /mnt/etc/resolv.conf.image && cp /etc/resolv.conf /mnt/etc/resolv.conf
arch-chroot /mnt
```

Then, inside the chroot:

```sh
passwd root && passwd alarm
usermod -aG wheel alarm
pacman-key --init && pacman-key --populate archlinuxarm
pacman -Syu --noconfirm linux-aarch64 sudo base-devel git
mkinitcpio -P
bootctl install
systemctl disable sshd
printf 'title Arch Linux ARM\nlinux /Image\ninitrd /initramfs-linux.img\noptions root=UUID=%s rw\n' \
  "$(findmnt -no UUID /)" > /boot/loader/entries/arch.conf
echo '%wheel ALL=(ALL:ALL) ALL' > /etc/sudoers.d/wheel
exit
```

Back in Alpine, run `mv /mnt/etc/resolv.conf.image /mnt/etc/resolv.conf`. Then run `poweroff`, remove the ISO from
the VM and start it.

### Rescape

Log in as `alarm`, clone this repository and follow [install.md](install.md). The clone holds committed work only.

The stock image runs `systemd-networkd`, so `rescape-setup` should leave NetworkManager off. To switch:

```sh
sudo systemctl disable --now systemd-networkd.service systemd-networkd.socket
sudo systemctl enable --now NetworkManager.service
```

Note anything that needed a change. It will probably be needed on the Pi too.
