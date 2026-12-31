# Testing

Everything is tested in one UEFI virtual machine: first the proof of the desktop on a
plain Arch install, later the Rescape installer image. The same VM builds the image, which needs an Arch machine.

The VM is temporary. It is not in the backup job's guest list and can be deleted when testing ends.

## What the VM can show

- The panel, docklike taskbar and Start menu on Wayfire.
- The lock screen on demand and after idle time.
- Opening and saving files from a Flatpak app.
- A services restart after being killed, and a rollback to a snapshot.
- A click-through install on an empty disk.

## What it cannot show

Version 0.3.0 ran on a real laptop and worked (reported by the maintainer, 2026-12-24), without saying which of these
were tried. They stay **unverified** on real hardware:

- Lock screen through suspend and resume, and monitor unplug and replug.
- Intel or AMD graphics behaviour, and how smooth blur and animations are.
- Wi-Fi, Bluetooth, battery and brightness keys.

## Results, 2026-12-23 (package 0.1.0)

VM 200: Arch cloud image, UEFI, `linux-lts` 6.18.70, Wayfire 0.11.0, virtio-gl on the Intel UHD 630.
`makepkg -si`, `sudo rescape-setup` and a reboot reach the login screen. Sessions were started with `systemd-run`
and `PAMName=login`, because no password was typed.

| Check | Result |
|---|---|
| Login screen | Shows, with Rescape preselected and the stock sessions hidden. **Logging in through it was not tried** |
| Panel, taskbar, Start menu, overview | Work; a click on a taskbar icon opens or switches to the app |
| Light and dark | Work from the panel button and `Super+T`. Apps already open may keep old colours until reopened |
| Apps | Firefox, Software and Text Editor open. Text Editor saved a file; its open dialog lists files, but opening one was not tried |
| Lock | Works by `Super+L` and by itself after 5 idle minutes; with the locker killed the desktop stayed hidden |
| Restart after a kill | Panel, wallpaper, settings, idle, polkit and network services all came back. Notifications not tried |
| Labwc fallback | Starts with the panel and wallpaper |
| Undo an update | Removing `swaybg` broke the wallpaper; `snapper undochange` brought it back |
| Booting a snapshot from GRUB | Not tried on this hand-built VM. Tried on an installed system, below |
| Unlock, lock on suspend, blur, sound, monitor replug, screenshot keys | **Not tested** |

## The login permission bug

A PAM login gets the ambient capability `CAP_WAKE_ALARM`. Wayfire passes it on, `bwrap` refuses to run with it, and
every image fails to load: the panel and lock screen abort and the wallpaper is black. `rescape-session` drops it,
and a `greetd.service` drop-in removes it from the bounding set.

## Restyle, 2026-12-23

Checked by screenshot in the VM, dark and light: desktop, taskbar, Start menu, file manager, terminal, window overview,
lock screen; in dark also the login screen and Software.

- Fixed: the panel stayed dead in a new session after hitting systemd's restart limit as the last one closed. Login now
  clears failed `rescape-*` units.
- **Not checked:** animations and blur by eye (screenshots cannot show them), notifications, menus and tooltips,
  Firefox's window, the Labwc session with the new theme, password login and unlock.

## Still different from the mockups

- The Start menu keeps Whisker's two columns and one-line entries; the login screen keeps ReGreet's fixed layout.
- Text Editor's writing area uses the app's own colour scheme.
- Some Start menu category icons are not Rescape icons.

## Installer image, 2026-12-23

`make iso` on VM 200 (about 1.7 GB), installed by clicking through Calamares on VM 201: UEFI without Secure Boot,
32 GB disk, "Erase disk".

| Check | Result |
|---|---|
| Live session | Boots to the desktop; the taskbar button opens the installer |
| Install | Completes; `/`, `/home`, package cache, logs and swap are separate btrfs subvolumes |
| First boot | Login screen; password login gives the desktop; Firefox and Text Editor download by themselves |
| Lock | `Super+L` locks and the password unlocks |
| System update | Reinstalling `linux-lts` takes a snapshot before and after, and the system boots again |
| Snapshot cleanup | No hourly snapshots; the daily cleanup timer is on and its service runs |
| Snapshot from GRUB | Boots to the login screen, read-only with a temporary writable layer. `systemd-remount-fs` shows as failed there |
| Not tried | Manual partitioning, install next to another system, a non-US keyboard, Wi-Fi, real hardware |

VM 201 has 3D graphics, so Proxmox cannot screenshot it. Screens were captured with `grim` through a serial debug
shell, added for testing only with `systemd.debug_shell=ttyS0`.

Bugs found by installing, all fixed:

- The live boot waited at `systemd-firstboot`.
- Calamares 3.4.3 compares filesystem names case-sensitively, so with kpmcore 26.12 it left every subvolume but `/`
  out of `fstab`. `iso/calamares/PKGBUILD` patches it.
- GRUB could not read the copied kernel: a btrfs file ending in a hole. The installer rewrites it.
- The live user was carried into the installed system.
- `grub-btrfsd` was not enabled, so snapshots never reached the boot menu.

## Laptop release, 2026-12-23 (package 0.2.0)

Image built on VM 200 and installed by clicking through Calamares on a new VM 201 (UEFI, 32 GB, virtio graphics
without 3D, so Proxmox can screenshot it). The battery was simulated with the kernel's `test_power` module.

That image was built before the wallpaper, on-screen feedback, taskbar and cursor changes (#5 to #8) and before the
installer readability and login panel restart fixes. The merged tree passes `shellcheck`, builds and installs, but
needs a new image and a fresh install before release.

| Check | Result |
|---|---|
| Install, first boot, password login, log out, log in again | Work |
| First login | "Your apps are ready" appears once Firefox and Text Editor are in. The panel takes about 8 seconds on the very first login, waiting for the GTK portal, and under a second later |
| Start menu: Log out, Shut down | Work; shut down asks first |
| Power button | Suspends and does not shut down |
| Start menu: Restart, Suspend, Lock | **Not clicked** |
| Battery panel icon, power saver when unplugged, balanced when plugged in | Work with the simulated battery |
| Screen off after idle | Works (tested with the timeout set to 1 minute) |
| Low battery warning at 10% | Shows. It offers Suspend and Shut down |
| Power off at low battery | UPower ordered it at 1% and the machine powered off |
| Suspend and resume | Locks, sleeps (s2idle), wakes and reconnects. **The screen does not come back in this VM**: Wayfire blocks in the `virtio_gpu` driver. Not seen on real hardware yet either way |
| Driver detection | Checked against eight made-up sets of graphics cards. A real NVIDIA driver install on VM 200 built an initramfs without `nouveau`; **no NVIDIA card has run it** |

Still to try on a real laptop: lid close and resume, the screen after suspend, brightness keys, dimming, Wi-Fi after
waking, Bluetooth, sound, an NVIDIA card, and battery drain while asleep and awake.

### Image from merged `main` (77c8f0d), same day

1,883,279,360 bytes, sha256 `7eea819c83c6111006a088d89f58833814b1a6fe47922c9e599a17a3f439e7ed`. Installed on VM 201.

Work: Aurora and Horizon wallpapers, Light mode, lock screen, cursor theme setting, installer slideshow.

Found, then fixed and checked by copying the changed files into the installed VM (the partition names in the live
session): grey taskbar icons after the first app download, Print Screen not bound to the key PCs send, the volume
message shown twice, and black partition names in the installer. **These fixes have not been through a new image.**
The slideshow still has a thin grey outline.

### Image from `main` at 8529a27 (pull requests 11 to 16)

Fresh install on VM 201. Works: first login (panel, messages and app icons without logging in again), log out and in,
volume message, Print Screen, reduced motion, lock screen following the chosen wallpaper, host name from the user's
name, first-boot service disabled once the apps are in, no failed units, readable partition names.

Found: the installer window was taller than a 1280x800 screen, because of how it was launched. Fixed.

The image was rebuilt with that fix and the "apps are ready" timeout, then installed again on VM 201: the installer
fits the screen with its button icons, the installation completes, first login downloads the apps and the message
goes away by itself. This is the image in release v0.2.0.

## Disk upkeep, 2026-12-23 (pull request 21)

On VM 200, already set up with package 0.2.0: the new package was installed over it and `sudo rescape-setup` run again.

| Check | Result |
|---|---|
| Upgrade | The package asks for `rescape-setup`; the second run keeps the apps and the network as they were |
| Snapshot cleanup | Leaves the 10 newest update snapshots of about 50, frees about 7 GB, and the GRUB snapshot list follows |
| Undo after a cleanup | Removing `swaybg` and then `snapper undochange` brought it back |
| Package cleanup | Keeps the last three versions (tried with made-up files) |
| Disk check | 26 GB in 30 seconds, no errors |
| Restart | Login screen, all three timers on, no failed units |
| Not tried | A new installer image, the installed system on VM 201, a real laptop's disk |

If Snapper is busy with something else, such as an update, the hourly cleanup stops with "Config is locked" and shows as a
failed unit. The next run finishes the job.

## Release 0.3.0, 2026-12-24 (pull request 3)

`make iso` on VM 200, installed by clicking through Calamares on VM 201 (UEFI, 32 GB, virtio graphics without 3D,
"Erase disk").

| Check | Result |
|---|---|
| Live session and install | Boots to the desktop; the installation completes and names the product Rescape Linux |
| First login | Password login gives the desktop; Firefox and Text Editor download; no failed units |
| Updates | The package repository is added to `pacman.conf` and our key is trusted |
| Login screen | Rescape preselected on four boots. An earlier build picked the Labwc fallback: ReGreet's order is random |
| Signed updates | Rehearsed in containers with a throwaway key. **Not yet tried from GitHub** |
| Not tried | Manual partitioning, install next to another system, Wi-Fi |
| Real hardware | Run on a real laptop by the maintainer, who reports it worked |

## Wallpaper chooser trial, 2026-12-24

Arch's `xfdesktop` 4.20.3 on VM 200 (package 0.3.0, Wayfire 0.11.0), with `swaybg` stopped.

| Check | Result |
|---|---|
| Draws on Wayfire, under the taskbar | Works |
| Settings window (`xfdesktop-settings`) | Opens and lists pictures; opens in Xfce's picture folder, not ours |
| Our wallpaper set through `xfconf`, desktop icons off | Applied at once, and kept after `xfdesktop` restarted |
| Light and dark switch | Picture stays as chosen; swapping our light and dark versions is still to be written |
| First start without our settings | Shows Xfce's picture and desktop icons, so defaults must be shipped |
| Memory | About 50 MB |
| Choosing a picture by clicking, right-click menu, two monitors, Labwc | **Not tried** |

## Wallpaper chooser in the package, 2026-12-24

Package 0.4.0 built on VM 200 and installed over 0.3.0; `rescape-setup` was not run again.

Works: our picture on first login, the light and dark swap, `rescape-theme wallpaper`, the blurred picture of the
chosen wallpaper on the lock screen, a picture from another folder left alone by a theme switch and a restart, the
settings window opening in our folder, and the login screen's picture path moved by the upgrade.

**Not tried:** choosing by clicking, the desktop's right-click menu, plugging in a second screen, Labwc, and the login
screen itself.

## Release 0.4.0, 2026-12-24 (pull request 11)

`iso/build.sh` on VM 200 from the release branch with the wallpaper chooser (pull request 13) merged in, installed on
VM 201 (UEFI, 32 GB, virtio graphics without 3D, "Erase disk"). The image is 1,725,298,688 bytes; 0.3.0 was
1,884,022,784.

The encrypted install used a first build. The unencrypted one used a second build with the taskbar icon and boot menu
fixes.

| Check | Result |
|---|---|
| Live session | Boots to the desktop without a network; the installer is first on the taskbar |
| Installer and the network | The "not connected" warning cleared within 30 seconds of connecting, with the installer open |
| Encrypted install | One passphrase at boot, then the login screen with its password box |
| Encrypted: update and undo | The update takes snapshots; `snapper undochange` brings back a removed program |
| Encrypted: snapshot boot | Starts from the boot menu and reaches the login screen |
| Unencrypted install | Login, update and undo work; no failed units; the boot menu says "Rescape Linux" |
| Light and dark switch | An open terminal stays open |
| Hung taskbar | `xfce4-panel` ignored the stop on 2 of about 5 switches, for 90 seconds each. The unit now stops waiting after 3. With that limit set by hand, 7 switches did not hang, so it was not seen to act |
| Screenshots | Taken on the first build, with the taskbar settings of the release applied by hand |
| Not tried | An image built from the final commit, the volume message (the VM has no sound device), manual partitioning, install next to another system, an offline install, Wi-Fi, Steam, real hardware |

### Image from `main` at ee49f1b, 2026-12-25

Built with `iso/build.sh` on VM 200 and installed twice on VM 201. The image is 1,725,298,688 bytes.

| Check | Result |
|---|---|
| Encrypted install | One passphrase at boot; the boot menu says "Rescape Linux"; login works |
| Wallpaper | Choosing by clicking in Settings, then Desktop, works and follows light and dark and the lock screen |
| Desktop right-click menu | Lists applications only, with no way to change the wallpaper |
| Update and undo | The update succeeds; `snapper undochange` brings back a removed program |
| Light and dark switch | 7 taskbar restarts took about a second or less; an open terminal stayed open; no failed units |
| Offline, unencrypted install | Installs without a network and has Firefox; Text Editor downloads after connecting |
| Not tried | A snapshot boot on this image, the volume message, manual partitioning, install next to another system, Wi-Fi, Steam, real hardware |

## Firewall and managed computers, 2026-12-25

The `ansible/` playbooks are not part of the package. VM 200 and VM 201 were rolled back to their earlier state
afterwards.

### Firewall on an upgrade

VM 200 with a 0.4.0 package built from `main`, upgraded to the package with the firewall (`pkgrel` raised in the VM's
copy only).

| Check | Result |
|---|---|
| Upgrade | Asks for `sudo rescape-setup`; running it twice works, and `firewalld` is enabled and running |
| After a restart | Still running, no failed units; SSH from another computer works |
| A test web server on port 8000 | Reachable from another computer before the upgrade, blocked after it, reachable from the VM itself |
| Allowing a service | The `firewall-cmd --add-service=mdns` command in [install.md](install.md) works |
| `ufw` enabled, or `firewalld` masked | `rescape-setup` says so and leaves the firewall off |

### Firewall from the installer

Image built on VM 200 from the firewall change (1,726,683,136 bytes), installed offline on VM 201 with "Erase disk",
unencrypted.

| Check | Result |
|---|---|
| First boot, no network | `firewalld` enabled and running, allowing `ssh` and `dhcpv6-client`; no failed system or user units |
| After connecting | NetworkManager's interface is in the `public` zone; Text Editor downloads |
| A test web server on port 8000 | Blocked from another computer while ping works; reachable with `firewalld` stopped |
| Not tried | An encrypted install, a snapshot boot, `sshd` on this system |

### The `rescape` role

VM 201 installed from the 0.3.0 image, upgraded to the package with the firewall, and prepared as
[managed.md](managed.md) says. The inventory created two users, later listed one as having left, turned the audit log
on and allowed only Text Editor from Flathub.

Problems found and fixed. Each fix was tried on the same computer:

- The allowed-apps list failed on a new computer, which has no `/etc/flatpak`, and it stopped updates for installed
  apps that it left out, Firefox here.
- Loading the audit rules a second time failed with "Rule exists".
- After a later task failed, SSH was never reloaded, so passwords were still accepted.
- ReGreet rewrites its state file without quotes, and the next run then added a user twice and broke the file.
- Ansible warned on every task.

The power settings lock was removed: a user could still change a setting that Xfce's `locked` attribute covered, also
with Rescape Linux's own default file moved aside.

| Check | Result |
|---|---|
| Run again | Nothing changes |
| SSH | A key works and password login is refused. Root login with a key on root's account was not tried |
| Passwords | An 8-character one is refused. `password1234` is accepted: the rule is about length, and Arch's small word list does not have it |
| Created user | Logs in at the login screen, locks and unlocks |
| User who left | Locked and expired; the login screen's password check fails |
| Screen lock | `swayidle` runs with the 300-second timeout |
| Firefox (Flatpak) | `about:policies` lists both policies, read with a headless screenshot. First start still asks to accept Mozilla's Terms of Use |
| Allowed apps | An app off the list cannot be installed; `flatpak update` runs without errors |
| Audit log | Changes to accounts are recorded |
| Not tried | The final role on a freshly installed computer, the policy for Arch's Firefox (on the 0.4.0 image), an encrypted disk, waiting for the lock to start by itself, a user who is logged in when marked as left, turning settings off again, check mode, Ansible Vault |

### `update.yml`

| Check | Result |
|---|---|
| Both VMs | The first is updated alone, then the second |
| Run again, with the fix for app updates | Nothing changes |
| `pacman` blocked on the first | It fails and the second is not touched |
| Not tried | `rescape_reboot`, and the messages that ask for `rescape-setup` or a restart |

VM 201 hung once in its virtual graphics driver (`virtio_gpu` updating the mouse cursor, `linux-lts` 6.18.71) at the
login screen, while the pointer was being driven from the host, and had to be powered off. The cause is not known.

## Entra ID sign-in trial, 2026-12-25

VM 200 with the 0.4.0 package and `sssd` 2.13.3, using its `idp` provider with `idp_type = entra_id`. Nothing from the
trial is in the package.

**Recommendation: do not use it on Rescape's computers yet.** Signing in works, unlocking did not, and there is no
offline sign-in. Every computer would also hold a secret that can read all users and groups.

What it needed:

- An app registration with the Microsoft Graph application permissions `User.Read.All` and `GroupMember.Read.All`,
  delegated `User.Read`, admin consent and a client secret.
- "Allow public client flows" turned on. With it off, no sign-in finished.
- `idp_request_timeout` above its default of 10 seconds. It was raised to 60 and then 300. It was changed in the same
  round as the setting above, so which of the two the first sign-in needed is not isolated.
- `pam_localuser.so` skipping `pam_sss.so` in the account rules of `system-auth`. Without it, local accounts could not
  use `sudo` while SSSD was stopped.
- `fallback_homedir = /home/%f`. With `%u`, an Entra user got the same home folder as a local user of that name.

| Check | Result |
|---|---|
| Looking up a user | Works |
| First login | Works: the desktop starts and the home folder is private to the user. A new user's forced password change interrupts the code sign-in, which then has to be repeated |
| The code on the login screen | Shows for a few seconds and disappears |
| Unlock | Never completed. The lock screen starts waiting as soon as it shows the code, so the time limit runs while the user is still signing in. Once Microsoft had issued the token, the screen stayed locked and nothing logged why |
| Codes on the lock screen | Each attempt adds a message with its code, and old ones stay |
| Offline, locked screen | No new code; the screen stays locked |
| Offline, sign-in through PAM | No code; still waiting when stopped after 100 seconds. The user's name still resolves |
| Local account | Signs in offline and with SSSD stopped |
| Restart | The login screen starts a sign-in for the last Entra user by itself, with an empty user name field |
| Disabled user | Microsoft refuses the code and no session starts. The login screen keeps waiting, and the name still resolves |
| Not tried | Wi-Fi and a captive portal, groups, `sshd`, the offline login screen itself, Conditional Access (the tenant has none) |

## Rescape Guard, 2026-12-25 (branch `feat/guard`)

VM 202: Arch cloud image, updated, with both packages built by `makepkg -si`.

Seen to work:

- `rescape-setup` enables the daily check and the firewall. Both are on after a restart.
- Turning the firewall off, opening a port, adding an account with full control, an empty password and a package from
  outside the repositories each changed the matching check. Remote login's button and **Undo** worked. A masked firewall
  was left alone. Without a network, updates showed **Not checked**.
- A normal user could not write the results or run a fix without a password.
- The malware scan installed ClamAV, updated its signatures, found the EICAR test file in a folder, counted an unreadable
  file, could be cancelled and left no process behind.
- The window by keyboard: a confirmation defaults to **No**, and Escape at the password prompt changes nothing.
- Updating from the published 0.3.0 through a local repository brought in `rescape-guard`.
- A masked timer stays masked after `rescape-setup`. Removing the packages left no units, settings or results.
- `make iso` builds an image with both packages.

Fixed after the first run: a restart wrongly reported as due, the window not opening on a real system, the Flatpak update
check failing once its cache was old, and two **Open** buttons on a notification.

Not tested: a fix approved with a password typed into the window's prompt, a scan of a
USB stick, a failed signature update, the window's **Trash** button, the Scan and Hidden pages in light, and real
hardware. `systemd-analyze security` rates the check's service 7.3 (medium).

### Install from that image

VM 203: a new 32 GB disk, "Erase disk", unencrypted, UEFI without Secure Boot. The session was started with
`systemd-run` from a debug shell, because no password was typed at the login screen.

Both packages were installed, the timer and the firewall were on, the first check ran about two minutes after boot, and
the window opened. The kernel settings were in effect.

Found: **Software sources** listed 585 packages as coming from outside the repositories, because a new installation has
no package lists yet. Fixed, and checked by copying the changed file into the installed system; **no image has been
built with the fix**.

On a new installation, installing ClamAV from the Scan page fails until the system has been updated once, and says so.

## Raspberry Pi image, 2026-12-25

`make pi-image` in a privileged Arch Linux ARM container on an M4 Mac, twice in a row; no mounts were left behind.
The image is 1.4 GB. **It has not run on a Raspberry Pi.**

| Check | Result |
|---|---|
| Contents | No passwords, SSH host keys, package keyring or machine ID; root is locked; Pi 4 boot files and Wi-Fi firmware present |
| First start, under `systemd-nspawn` | The questions work; wrong entries are asked again. Stopped at the password, it asks again and finishes. The next start asks nothing |
| Settings | Keyboard (also for the desktop), time zone, computer name, user in `wheel` and the package keys are set |
| Filling a card | The growing step, run on its own, took a 7 GB image to 14 GB |
| Failed in the container | The login screen (`greetd` cannot lock memory there), remounting `/`, and the app download (the image cannot grow there, so it ran out of space) |
| Not tried | Booting on a Pi: kernel, graphics, login screen, desktop, Wi-Fi, Bluetooth, sound, updates and undo |

## Release 0.4.0 pre-release

Published without a new test of the released commit, on request. The records above are of earlier commits, and the
Raspberry Pi image has not run on a Pi.

## Secure Boot, 2026-12-29

On Proxmox with UEFI and Microsoft's keys, not on a real computer. **No laptop has been tried yet**, and neither has
NVIDIA's driver with Secure Boot on.

First by hand, to see whether it can work at all (VM 205, `linux-lts` 6.18.71, GRUB 2.16, Fedora's `shim` 16.1-7), with
and without a virtual TPM:

| Check | Result |
|---|---|
| `shim` starts our signed GRUB, which opens a LUKS1 disk and starts the signed kernel | Works; `mokutil --sb-state` says enabled |
| A key it does not know | Refused: *Security Violation*. Accepting the certificate from the disk works |
| An unsigned kernel | Refused by GRUB: *bad shim loader signature* |
| A snapshot with a signed kernel | Starts |
| Reinstalling `linux-lts` | `sbctl`'s hook signs the new kernel |
| Choosing *Continue boot* instead of *Enroll MOK* | The question is gone; accepting `rescape-linux.cer` from the disk repairs it |
| Kernel lockdown | Stays off, so NVIDIA's module is not ruled out by it |

Then with installer images built by `iso/build.sh`, clicked through Calamares ("Erase disk") on three VMs with 3.5 GB and
a virtual TPM. The blue screens were answered as the website says.

| Check | Encrypted, Secure Boot on (VM 205) | Not encrypted, on (VM 206) | Encrypted, off (VM 207) |
|---|---|---|---|
| Start of the stick | Asks for the key once, then the desktop | The same | No question |
| Installing, then the first start | Key accepted, login screen | The same, answered with the stick still in | No question, no key, `shim` not used |
| `linux-lts` reinstalled, restart | Signed, starts | Signed, starts | Not tried |
| An older snapshot from the GRUB menu | Starts | Starts | Not tried |
| Security | Good | Good; disk encryption is advice | Says nothing about Secure Boot |

| Further check | Result |
|---|---|
| An unsigned kernel | Security reports it before the restart and names the file; GRUB then refuses it; a snapshot still starts |
| Switching the computer off at the question | The question is gone; accepting `rescape-linux.cer` from the disk repairs it |
| `rescape-setup --secure-boot` twice | No second firmware entry, no second question |
| Signing made to fail during a second run | The boot loader in use and its copy stay signed; VM 206 restarts |
| GRUB, its copy, the kernel or a snapshot's kernel unsigned, one at a time | Security reports each: the first three as a problem, the snapshot as advice |
| `shim` missing, damaged, or its copy replaced (2026-12-31) | Security reports a problem, advice and advice |
| The spare copies in `EFI/BOOT` missing (2026-12-31) | Security reports advice; the command it names puts them back |
| Secure Boot off on VM 207, with the key not accepted, waiting for the blue screen, or GRUB unsigned (2026-12-31) | Security says it is not ready to be turned on; once all is right, it says to turn it on |
| `shim` told to check nothing (pretended), the key not accepted, or a key that is not ours, on VM 206 (2026-12-31) | Security reports advice, a problem, and nothing |
| A new image, built from commit e0524c9, installed on VM 205, encrypted, Secure Boot on (2026-12-31) | Key accepted, starts, everything signed, Security good |
| The installer's Secure Boot step with Secure Boot on, off, missing and unreadable, in a chroot (2026-12-31) | Skipped only when off or missing; if the firmware's settings cannot be read, it fails before it changes anything |
| Turning it on later, on VM 207, with no folder of ours on the EFI partition | Works |
| Firmware reset to factory settings after that | Starts through the fallback folder, once the certificate is accepted |
| Not tried | Real hardware, NVIDIA's driver, a computer that also has Windows, sticks made by copying files, a `shim` update |

Found and fixed on the way: the notice about the question covered the installer's buttons, GRUB drew its menu frame as
question marks, and running the setup twice left an old entry in that menu. Codex's review then found that a power cut
during a second run left the boot loader unsigned, and that Security did not look at snapshots. The installer images were
built before those two fixes; the fixed setup was run on VM 206, also in a chroot as the installer does.

GRUB's menu also lists the firmware's own entries as "(EFI BootNext)", with Secure Boot on or off. Arch's `grub` package
adds them, not we.

## Rehearsing updates

`tools/rehearse.sh` resets a Proxmox VM, moves it from one day of Arch's archive to another, restarts, types the password
at the login screen and checks the desktop, the lock screen and a Flatpak app. It runs where it can reach the Proxmox
host and the VM over SSH; `tools/rehearse.sh` without arguments says what the VM needs.

### First results, 2026-12-25

VM 204 on pve-1 (UEFI, 4 cores, 4 GB, 32 GB, virtio graphics without 3D). Snapshot `base` is a fresh 0.3.0 install;
snapshot `main` is that upgraded with packages built from `main` at 7c2f532 (0.4.0 with Rescape Guard), at Arch
2026/12/24. It is an upgraded system, not an install from a `main` image.

| Run | Result |
|---|---|
| `main`, no change of date | 14 of 14 checks pass, about 3 minutes |
| A real update, 2026/12/23 to 2026/12/24 (kernel, systemd) | 14 of 14 checks pass. Ten runs of ten, about 5 minutes each, so no false alarm |
| Fault `no-wallpaper` | Caught: the wallpaper check fails |
| Fault `no-greetd` | Caught: no login screen |
| Fault `no-images` | Caught: file manager, terminal and lock screen fail. **The blank-screen check passed**, so it only catches a near-black screen |
| The login permission bug, put back | **Nothing breaks.** Without our two protections a login no longer gets `CAP_WAKE_ALARM` here; forced onto the compositor, icons and wallpaper still show. Why is not established, and the protections stay. `no-images` replaces this fault |

Not done: the 13-week replay, and falling back by itself at boot.

## Window frames and taskbar fixes, 2026-12-29

VM 204 at its `main` snapshot, with the package built from this change by `makepkg` and installed over it. The session was
started by `greetd` without a password.

| Check | Result |
|---|---|
| Teams (Flatpak, `teams_for_linux`) before | No title bar, buttons or border |
| Teams after | Has a frame. Minimise, maximise, close, double-click and dragging by the title work. Closing leaves it running in the tray, which is Teams's own choice |
| `mpv` and `xterm` | Get the same frame. Fullscreen in `mpv` hides it and brings it back |
| Files, Firefox, Text Editor, Settings | Keep their own frame, with no second one |
| Light and dark switch with windows open | The frame and its title change colour |
| Mousepad (Flatpak, GTK 3) in dark mode | Was white, now dark, and follows a switch while open |
| Taskbar | A closed app no longer stays marked as open; one underline instead of two; the battery percentage no longer touches its icon (battery simulated with `test_power`) |
| Memory after login, nothing open | 648 MB used in all, of 3.8 GB. Teams alone added about 450 MB |
| Steam | **Not seen.** Its updater cannot get through this network's web filter. An `xterm` made to refuse a frame, as Steam may, got none, and got one with `forced_views` |
| Not tried | Labwc, a scaled screen, touch, a new installer image, real hardware |

## Release 0.4.1, 2026-12-29

Packages and image built on VM 204 from 0fae9b9 with that day's Arch packages. The image is 1,676,904,448 bytes. It was
installed on VM 201 (UEFI without Secure Boot, 32 GB) by clicking through the installer: "Erase disk", unencrypted.

| Check | Result |
|---|---|
| Update from 0.4.0 | The published 0.4.0 packages were updated with `pacman -U`. After a restart, login through the login screen works, and the taskbar's own underline is turned off. No failed units or crashes |
| Contents | Only the files changed since 0.4.0 differ from its packages |
| Arch updates | 32 packages updated after that; the login screen comes back on the new kernel |
| Live session and install | Boots to the desktop; the installer has the new title bar and completes in about three minutes |
| Installed system | Login works; both packages are 0.4.1; the firewall and the security check's timer are on; Text Editor downloads after the first login; no failed units or crashes |
| Update repository | The installed system reads the signed list |
| Not tried | An encrypted install, an offline install, manual partitioning, a snapshot boot, Steam, Labwc, Wi-Fi, a Raspberry Pi, real hardware |
