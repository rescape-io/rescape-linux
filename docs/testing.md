# Testing

Everything is tested in one UEFI virtual machine on the Proxmox host `pve-1`: first the proof of the desktop on a
plain Arch install, later the Rescape installer image. The same VM builds the image, which needs an Arch machine.

The VM is temporary. It is not in the backup job's guest list and can be deleted when testing ends.

## What the VM can show

- The panel, docklike taskbar and Start menu on Wayfire.
- The lock screen on demand and after idle time.
- Opening and saving files from a Flatpak app.
- A services restart after being killed, and a rollback to a snapshot.
- A click-through install on an empty disk.

## What it cannot show

These stay **unverified** until Rescape runs on real hardware:

- Lock screen through suspend and resume, and monitor unplug and replug.
- Intel or AMD graphics behaviour, and how smooth blur and animations are.
- Wi-Fi, Bluetooth, battery and brightness keys.

## Results, 2026-12-23 (package 0.1.0)

VM 200 on `pve-1`: Arch cloud image, UEFI, `linux-lts` 6.18.70, Wayfire 0.11.0, virtio-gl on the Intel UHD 630.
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
| Booting a snapshot from GRUB | The menu entries exist. **Not tried.** The image lacks `grub-btrfs`'s overlay hook, which is for busybox initramfs, so a read-only snapshot may not boot cleanly |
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
