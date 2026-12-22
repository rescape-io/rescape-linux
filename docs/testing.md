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

## Proof run (go/no-go)

On a plain Arch install in the VM: `proof/setup.sh`, then `proof/session.sh` on its console.

| Check | Pass when |
|---|---|
| Panel | Full width at the bottom, stays after opening and closing windows |
| Docklike | Shows running apps, marks the focused one, clicking switches to it |
| Start menu | `Super+Space` and the orb open it above the panel |
| Lock | `Super+L` and 5 minutes idle lock; the desktop is never visible; the password unlocks |
| Blur | The wallpaper behind the panel is blurred (software rendering may make it slow) |
| Flatpak | Text Editor opens and saves a file in your home folder |

If the panel, docklike or the lock screen fails, stop and decide again.

## Results, 2026-12-23

VM 200 on `pve-1`: Arch cloud image, UEFI, Wayfire 0.11.0, virtio-gl on the Intel UHD 630.

| Check | Result |
|---|---|
| Panel, docklike, Start menu | Work. Docklike marks running apps; clicking to switch was not tried |
| Lock | `Super+L` locks and looks as designed. With the locker killed the desktop stayed hidden, and a new locker took over |
| Unlock with password, lock after 5 minutes idle | **Not tested** |
| Flatpak open and save | Save works through the file dialog; opening was not tried |
| Blur | **Not verified** |

**Found:** started from a PAM login, the session held the ambient capability `CAP_WAKE_ALARM`. Wayfire passed it to
its children, `bwrap` refused to run, and every image failed to load: the panel and lock screen aborted and the
wallpaper was black. `proof/session.sh` drops it. The test session was started with `systemd-run` and `PAMName=login`;
a login through greetd is expected to do the same but was not tried.

Also seen: titlebar text is larger than designed and the window buttons are Wayfire's grey circles. Pinned apps that
are not installed show as gear icons, and the theme switch has no launcher yet.
