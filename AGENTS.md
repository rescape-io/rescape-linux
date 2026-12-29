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

## Code Review Rules

Look for what would reach people's computers and is hard to undo. CI already checks shell style, version numbers, package
names and that the website builds.

### Running as root

- Flag a path, command or unchecked word from a caller that reaches something Rescape Guard runs as root.
  Safe path: the caller names one of a fixed list, and the code holds the rest.
- Flag a security check that can say good when it could not find out, for example after a failed command or empty output.
  Safe path: it says that it could not check.

### Starting and updating

- Flag a change to the setup, the installer, snapshots or boot files that can leave a computer unable to start, or that
  does harm when it is interrupted or run twice. Safe path: the old way to start stays until the new one is complete.
- Flag a change that overwrites a person's own settings. Safe path: our defaults live under
  `/usr/share/rescape-linux/xdg`, and a changed file is left alone.

### Downloads and keys

- Flag a download that is not pinned by a checksum or signature, a secret that could end up in the repository, a package,
  an image or a log, and a workflow that runs on our own machines. Packages from `pacman` and Flatpak are signed and need
  no pin.

### What we tell people

- Flag a statement on the website or in `docs/` that the change makes untrue, and one that claims more than
  `docs/testing.md` records. The dated records in `docs/testing.md` say what was true then; they are not updated.
