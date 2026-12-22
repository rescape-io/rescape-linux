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

On a plain Arch install in the VM: `proof/setup.sh`, then `wayfire -c ~/wayfire-proof.ini` on its console.

| Check | Pass when |
|---|---|
| Panel | Full width at the bottom, stays after opening and closing windows |
| Docklike | Shows running apps, marks the focused one, clicking switches to it |
| Start menu | `Super+Space` and the orb open it above the panel |
| Lock | `Super+L` and 5 minutes idle lock; the desktop is never visible; the password unlocks |
| Blur | The wallpaper behind the panel is blurred (software rendering may make it slow) |
| Flatpak | Text Editor opens and saves a file in your home folder |

If the panel, docklike or the lock screen fails, stop and decide again.
