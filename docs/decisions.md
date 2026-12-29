# Decisions

Taken 2026-12-23.

| Decision | Why | What it costs |
|---|---|---|
| Arch Linux | Current Wayfire is an official package. Debian 13 ships 0.9.0 and Ubuntu 26.04 ships 0.10.0, both without later crash fixes; Ubuntu 26.10 removed Wayfire | Arch is not stable in the Debian sense |
| Wayfire | Animations and blur | A compositor crash closes every app, so Labwc stays as a fallback |
| A tried date of Arch, being proven (2026-12-25): a lab rehearses each day of Arch's archive on VMs, and computers take the approved day from Arch. We do not mirror Arch. Until it works, live mirrors | An Arch breakage can reach a machine before we know of it. A machine does the weekly work that ruled out a channel before | Waits when the archive is down; real hardware is not tried until the lab has a laptop |
| Snapshots and `linux-lts` | A bad update can be undone | Needs btrfs and GRUB on PCs |
| Keep 10 snapshots and three versions of each package; check the disk monthly | Old updates otherwise fill a small disk. Arch's own timers do it | Only about the last five updates can be undone |
| `firewalld`, on for everyone, with its own `public` zone | Company and public networks are not trusted. An official package that works with NetworkManager, and no rules of ours to keep | Printer discovery and receiving files need a service allowed by hand |
| Managed computers with Ansible over SSH, from the administrator's own computer | No server or daemon to keep up | A computer that is off or away is not reached; settings, not tamper-proofing |
| Local accounts on managed computers, no directory sign-in | No directory to run, and login works without a network | People are added and removed by running the playbook |
| Flatpak only, except Arch's Firefox on the installer image and on systems installed from it | One way to install apps, separate from the system; a browser is needed before a network is set up | Apps follow light and dark but not the whole theme; Firefox updates with `pacman` |
| Graphical installer (archiso + Calamares) | Easy to install | The largest upkeep job: rebuilt and sometimes fixed |
| No `pixdecor` | It runs inside the compositor and needs rebuilding with each Wayfire release | Apps draw their own frames; one that leaves it to the desktop, such as Teams, gets the plainer frame of Wayfire's own `decoration` plugin: square, with faint button symbols |
| Updates from a signed package repository, as files on a GitHub release; no build server | Fixes reach installed computers with `pacman -Syu`. Anyone can download from GitHub, and it is one less server of ours to keep up: `pacman` updates nothing if one repository cannot be reached | A signing key to keep safe ([release.md](release.md)); while GitHub is down, nothing updates |
| Test in a Proxmox VM, no spare PC | Nothing extra to set up | Suspend, monitor replug, real graphics and smooth motion are not tested |
| Laptops from the first release: `power-profiles-daemon` and `xfce4-power-manager` | Official packages with a settings window; TLP conflicts with the first and needs tuning per model | systemd must keep the lid and buttons, or closing the lid only locks |
| Power off at 2% battery, no hibernation | Hibernation needs a resume setup that snapshots and a swap file make fragile | Sleep still uses battery; a laptop left asleep for days shuts down |
| NVIDIA's open driver, downloaded during installation | It is about 340 MB and only some computers need it. Only GTX 16, RTX 20 and later: Arch has no driver for older ones | Needs a network during installation, or `sudo rescape-setup --drivers` later |
| The website (`site/` and `docs/`) lives here; GitHub Pages publishes it at linux.rescape.io when a version is released | The page changes in the same pull request as the feature, and there is no web server to keep | A fix between versions is published by hand; Pages cannot send our security headers |
| The code, pull requests, CI and releases are on public GitHub, on GitHub's own runners | Anyone can read, download and report. A runner on our network would run a stranger's pull request there | Depends on GitHub |
| Raspberry Pi 4 gets its own SD card image, on Arch Linux ARM | Same `PKGBUILD` and package versions as PCs; Raspberry Pi OS would need a second packaging | A volunteer project, separate from Arch; no snapshot boot menu |
| Apple Silicon through Asahi Alarm, tried on one M1 Air | Same `PKGBUILD`; Fedora Asahi Remix would need a second packaging | A volunteer project with its own kernel and repository; no Mac installer image |
| No Entra ID sign-in for now; managed computers keep local accounts | A trial with SSSD needed a code on a second device at each sign-in, never completed an unlock and has no offline sign-in ([testing.md](testing.md)) | People have a second password, and accounts are disabled with Ansible |
| A security check, Rescape Guard, on by default, as its own package built from this repository (`guard/`) | A home user is otherwise never told that a default no longer holds. It needs system access, so it cannot be a Flatpak. Its own folder and package let it move to its own repository later | Code of ours that runs as root once a day and has to follow Arch's changes |
| Firmware updates with `fwupd`, offered in Software | An official package that runs only when asked; firmware holes are otherwise never closed | Only for computers whose maker takes part; not tested on real hardware |
| Secure Boot with Fedora's `shim`, which Microsoft signed, pinned by checksum; a key per image, thrown away after the build, and one per computer, made with `sbctl` | Some laptops do not let people turn Secure Boot off. Arch's `shim` is not signed, and our own would need a public review, a company certificate and repeated signing | People confirm a key on a blue screen twice. We raise `shim` by hand when Fedora does, and label GRUB with the fixes it has until Arch does |
| It checks settings; no threat detection, no background daemon, malware scan only on request | Little memory and upkeep, and few false alarms | It cannot say whether someone has already broken in |

Disk encryption is an option in the installer, ticked by default: LUKS1 with `/boot` inside, so that GRUB can boot a
snapshot with its own kernel.
Planned: encryption will later be the only choice. No date is set, and computers installed without it stay as they are.

The promise, for people leaving Windows who never want a terminal: **every system update is tried before it reaches
yours**. It is not made in public until the rehearsal has run for 30 days. System updates are Arch's packages, not Flatpak
apps or packages a user adds. It covers x86_64 computers only: the
Raspberry Pi follows Arch Linux ARM. [testing.md](testing.md) says how far the proof is.
