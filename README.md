# Rescape Linux

A beautiful, dependable Xfce desktop on Arch Linux with Wayfire. Built to need as little upkeep as possible: one
package of our look and settings on top of official Arch packages, and a USB image with a graphical installer.

**Status (2026-12-23): design approved.** Nothing is installable yet, and Wayfire with the Xfce
panel has not been proven on real hardware.

## Shape

| Part | What |
|---|---|
| Base | Arch Linux, live mirrors, `linux-lts` |
| Desktop | Wayfire; Xfce panel, docklike taskbar, Whisker Menu, Thunar, terminal. Labwc as a fallback session |
| Apps | Flatpak only. No Snap, no AUR packages on an installed system |
| Undo | btrfs snapshot before every system update, selectable at boot |
| Hardware | PCs with UEFI and Intel or AMD graphics. Raspberry Pi 5 and 4 later |

## Order of work

1. Repository and design approval.
2. Proof in a test VM on Proxmox ([docs/testing.md](docs/testing.md)). If the panel or the lock screen fails, stop and
   decide again.
3. The package and `rescape-setup`.
4. The installer image.
5. Two weeks of daily use, with one update and one rollback.

What a VM cannot show stays unverified until Rescape runs on a real PC.

The decisions behind this are in [docs/decisions.md](docs/decisions.md); the look is in [docs/design.md](docs/design.md).

## Layout

- `files/`: themes, icons, wallpapers, fonts, brand marks and desktop config.
- `tools/`: renders the icon themes (`python3 tools/render-icons.py`); the output is committed.
- `docs/`: decisions and design.

`files/themes` and `files/config` were copied from a single-machine setup and still name its helper scripts, apps and
compositor. They are adapted in step 3.

## Origin

Copied from `rescape/rescape-lab`, `ansible/roles/desktop`, at commit `b542001`. That role still runs its own
desktop; the two copies are allowed to differ.
