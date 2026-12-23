# Install

On an Arch Linux machine with UEFI. Snapshots need a btrfs root and GRUB. Read [testing.md](testing.md) first: this
is not proven on real hardware.

```bash
git clone <this repository> rescape-linux && cd rescape-linux
makepkg -si
sudo rescape-setup
reboot
```

`rescape-setup` adds `linux-lts` (x86_64) and snapshot tools, adds Flathub with Firefox and Text Editor, and replaces
the greetd configuration (the old files are kept as `*.before-rescape`). If `systemd-networkd` manages the network it
stays in charge; otherwise NetworkManager is enabled. To boot `linux-lts`, check the GRUB menu's default.

## Update

`sudo pacman -Syu` for the system, `flatpak update` for apps, and `git pull && makepkg -si` for Rescape.

## When an update breaks something

- Only the desktop: pick **Rescape (Labwc fallback)** at the login screen.
- More than that: choose a snapshot under *Arch Linux snapshots* in the GRUB menu, then `sudo snapper list` and
  `sudo snapper undochange <number>..0` to revert the files. `undochange` has been tried in the test VM; booting a snapshot from GRUB **has not**.

## Your own settings

Files in `~/.config` win over Rescape's defaults. For Wayfire, copy `/usr/share/rescape-linux/wayfire.ini` to
`~/.config/wayfire.ini`, replace the `@...@` colours, and edit the copy.
