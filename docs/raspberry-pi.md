# Raspberry Pi

An SD card image for a **Raspberry Pi 4 with 4 GB or more**, on Arch Linux ARM. It is a pre-release:
**it has not yet run on a Pi**. A Pi 5 may start it but is not tested; a Pi 3 and older are not supported.

[Download the image](https://github.com/rescape-io/rescape-linux/releases/download/v0.4.0/rescape-linux-0.4.0-raspberrypi.img.xz) and its [checksum](https://github.com/rescape-io/rescape-linux/releases/download/v0.4.0/rescape-linux-0.4.0-raspberrypi.img.xz.sha256).

## What you need

- A Pi 4 with 4 GB or more and its 3 A power supply. A weaker supply causes random errors and a damaged card.
- An SD card or USB SSD of 16 GB or more. An SSD is faster.
- A screen, a keyboard and a mouse.

## Build it yourself

On Arch Linux ARM (aarch64) with sudo and about 15 GB free:

```bash
make pi-image
```

The result is `out/rescape-linux-<version>-raspberrypi.img.xz` with its `.sha256`.

## Write it

Check the file against the `.sha256`, then write it with [Raspberry Pi Imager](https://www.raspberrypi.com/software/):
*Choose OS*, *Use custom*. Do not apply Imager's settings (user name, Wi-Fi): the image does not read them.

## First start

The Pi fills the card and asks, on a plain text screen, for:

1. Your keyboard, time zone and a name for the computer.
2. A user name and a password of 8 characters or more. That user can use `sudo`.

Then the login screen appears. Connect to Wi-Fi from the taskbar. Text Editor downloads once you are online; Firefox
is already there. If the power goes off during the questions, they are asked again.

## Updates and undo

Update with `sudo pacman -Syu`, as on a PC. Updates come from Arch Linux ARM, a volunteer project separate from
Arch Linux.

Each update takes a snapshot before and after. A Pi has no boot menu for them, so undo from the running system:

```bash
sudo snapper -c root list
sudo snapper -c root undochange <before>..<after>
```

**A kernel update needs one more step.** The kernel is on the boot partition, which snapshots do not cover. If the
update changed `linux-rpi`, `raspberrypi-bootloader` or `firmware-raspberrypi`, reinstall the old versions from the
package cache before restarting, for example:

```bash
sudo pacman -U /var/cache/pacman/pkg/linux-rpi-<old version>-aarch64.pkg.tar.xz
```

`pacman` keeps the last three versions. A Pi that does not start cannot be repaired from itself: write the card again.

## Differences from a PC

| Area | On the Pi |
|---|---|
| Kernel | `linux-rpi`, Raspberry Pi's own. No `linux-lts` |
| Disk | A FAT `/boot`, then btrfs. No disk encryption |
| Swap | Compressed, in memory (`zram`) |
| Video | Do not expect hardware video decoding |

## Trial on a Pi 4

| Check | Pass |
|---|---|
| Start | Reaches the questions, then the login screen; the disk fills the card |
| Login, lock, unlock, restart, power off | Work with the password |
| Opening, moving and switching windows at 1080p | Looks smooth, with blur and animations on |
| Firefox | Opens; 1080p video is watchable |
| Memory (`free -h`) | Recorded idle and with Firefox open; no apps killed |
| Wi-Fi, Bluetooth, HDMI sound, light and dark | Work |
| `sudo pacman -Syu` with a kernel update, then undo | Starts again both times |

Also note 4K, two monitors and the Labwc session. If everything is too small, put
`profile { output HDMI-A-1 scale 1.5 }`, one item per line, in `~/.config/kanshi/config`; check the output's name
with `wlr-randr`.

If Wayfire is not smooth, blur is turned off first. Labwc, which Raspberry Pi OS uses, is the fallback.
