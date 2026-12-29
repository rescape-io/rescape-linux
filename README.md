# Rescape Linux

A beautiful, dependable Xfce desktop on Arch Linux with Wayfire. Built to need as little upkeep as possible: our
look and settings and a small security check on top of official Arch packages, and a USB image with a graphical installer.

**Status (2026-12-24): version 0.3.0 has run on a real laptop.** Later changes have been tried in test VMs only. To build
the image or install on Arch, see [docs/install.md](docs/install.md). To look after several computers, see
[docs/managed.md](docs/managed.md).

## Shape

| Part | What |
|---|---|
| Base | Arch Linux, live mirrors, `linux-lts` |
| Desktop | Wayfire; Xfce panel, docklike taskbar, Whisker Menu, Thunar, terminal. Labwc as a fallback session |
| Apps | Flatpak, and Arch's Firefox on the image. No Snap, no AUR packages on an installed system |
| Laptops | Power saver on battery, dimming, screen off, suspend on lid close or idle, low battery warning ([details](docs/install.md#power)) |
| Security | A daily check of the settings, with plain explanations and fixes, and an optional malware scan ([details](docs/guard.md)) |
| Undo | btrfs snapshot before every system update, selectable at boot |
| Hardware | PCs with UEFI and Intel, AMD or NVIDIA graphics. Raspberry Pi 4: [being tried](docs/raspberry-pi.md). MacBook Air M1: [being tried](docs/mac.md) |

## Order of work

1. Repository and design approval.
2. Proof in a test VM on Proxmox ([docs/testing.md](docs/testing.md)). If the panel or the lock screen fails, stop and
   decide again.
3. The package and `rescape-setup`.
4. The installer image.
5. Two weeks of daily use, with one update and one rollback.

What a VM cannot show stays unverified until Rescape runs on a real PC.

The decisions behind this are in [docs/decisions.md](docs/decisions.md); the look is in [docs/design.md](docs/design.md).
To report a security problem, see [SECURITY.md](SECURITY.md).

## Layout

- `PKGBUILD`: the package, built from this checkout.
- `bin/`: `rescape-setup` (once, as root), `rescape-session`, `rescape-theme`, `rescape-lock`, `rescape-osd`,
  `rescape-panel`, `rescape-welcome`.
- `guard/`: the security check, a package of its own ([docs/guard.md](docs/guard.md)).
- `files/`: themes, icons, wallpapers, fonts, brand marks, default configs, session entries, service units.
- `ansible/`: playbooks for managed computers ([docs/managed.md](docs/managed.md)).
- `tools/`: renders the icon themes (`python3 tools/render-icons.py`); the output is committed.
  `tools/check-versions.sh` and `tools/check-packages.sh` are what CI runs: one version everywhere, and Arch still has
  every package we need (weekly). `tools/rehearse.sh` tries an Arch
  update on a test VM ([docs/testing.md](docs/testing.md)).
- `docs/`: install, testing, releases, decisions and design. Also published on the website.
- `site/`: the landing page. `site/build.sh <folder>` builds it with the docs (needs `pandoc`).

## Origin

Copied from `rescape/rescape-lab`, `ansible/roles/desktop`, at commit `b542001`. That role still runs its own
desktop; the two copies are allowed to differ.
