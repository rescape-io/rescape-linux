# AGENTS.md

Guidance for AI agents working on or reviewing this repository. Read [docs/decisions.md](docs/decisions.md) first.

## Rules

- **Low upkeep beats features.** Before adding a script, daemon or dependency, check that a standard Arch package
  does not already do the job.
- Depend only on official Arch packages. There are two exceptions. Calamares is built from a pinned release with a
  checksum while the installer image is built, and removed from the installed system. Fedora's `shim`, signed by
  Microsoft and pinned by checksum, is in `rescape-secureboot`, because Arch's is not signed. The Raspberry Pi image alone
  uses Arch Linux ARM's packages.
- No third-party plugin inside the compositor.
- Any way of starting a compositor must drop ambient capabilities first, as `bin/rescape-session` and the greetd
  drop-in do, or image loading breaks ([docs/testing.md](docs/testing.md)).
- `guard/` is its own package and imports nothing from the desktop. Nothing it runs as root takes a path or command from
  a caller, and a check that cannot find out never reports good.
- Apps come from Flatpak. The package installs the desktop, not applications. The one exception is Arch's Firefox on the
  installer image, which systems installed from it keep, so that there is a browser before and without a network.
- The package stays `arch=any`. Nothing outside the installer and `rescape-setup` may assume x86_64, GRUB or Intel
  graphics, so a Raspberry Pi port stays possible.
- Defaults go under `/usr/share/rescape-linux/xdg`, so a user's `~/.config` wins.
- No secrets, tokens or keys in the repository or the installer image.
- Unpinned downloads are not allowed.
- The repository is public and lives on GitHub. Never run its workflows on a self-hosted runner.
- A change to what users see or do updates `site/index.html` and `docs/` in the same pull request. GitHub Pages publishes
  the site when a version is released.
- Commits: imperative subject, a body that says why, one concern per change.
