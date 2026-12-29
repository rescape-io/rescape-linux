# Install

## From the USB image

Download the `.iso` from the [newest release](https://github.com/rescape-io/rescape-linux/releases) and check it
against `SHA256SUMS`. Steps for making the USB stick on Linux,
macOS and Windows are on the [front page](https://linux.rescape.io/#install).

`SHA256SUMS` alone shows that the download is complete, not who made it. A release that also lists `SHA256SUMS.sig` can
be checked for that too: it is made with the key that signs our updates. On Linux, with both files in the same folder:

```bash
curl -fLO https://raw.githubusercontent.com/rescape-io/rescape-linux/198e848bda6f29e78639aa82985faf3ca949c428/files/keyring/rescape.gpg
```

```bash
gpgv --keyring ./rescape.gpg SHA256SUMS.sig SHA256SUMS
```

It must say `Good signature` and name the key `509BC91DB1B545A947B2C30ACBFAFA34E060164F`. Keep that number: comparing it
with the one you noted last time is what shows that the key has not been swapped. The first time, it shows only that the
download fits this page.

The computer needs UEFI. With Secure Boot on, a blue screen asks one question first: see [Secure Boot](#secure-boot). Write
the image to a USB stick, boot it, try the desktop, then click
**Install** (the first icon on the taskbar). The disk you pick is erased unless you partition by hand. The installed
system uses btrfs with snapshots. Firefox is on the image and works without a network; Text Editor downloads on first boot.

**Encrypt system** is ticked on the disk page, to protect your files if the laptop is lost. You choose a password there
and type it at every start, before the login screen:

- The boot prompt uses a **US keyboard layout**, so choose a password you can type on it.
- Unlocking takes a few seconds.
- A forgotten disk password **cannot be recovered**.

You can untick it. Anyone who has the laptop can then read the disk, and an installed system cannot be encrypted later.

Connect to the network before installing, from the taskbar. The Wi-Fi connection is kept in the installed system, and
an NVIDIA driver can be downloaded. If you connect while the installer is open, its first page notices within a few
seconds.

Read [testing.md](testing.md) first: little of this has been checked on real hardware.

Looking after several computers? See [managed.md](managed.md).

### Build the image

On an Arch x86_64 machine with sudo and about 15 GB free:

```bash
make iso
```

The result is in `out/`. It builds Calamares from a pinned release (`iso/calamares/PKGBUILD`); to update it, change
`pkgver` and the checksum. If a rebuild fails after an Arch library update, this is the first place to look.

## On an existing Arch Linux

On an Arch Linux machine with UEFI. Snapshots need a btrfs root and GRUB. Read [testing.md](testing.md) first: little
of this has been checked on real hardware.

```bash
git clone https://github.com/rescape-io/rescape-linux.git && cd rescape-linux
makepkg -si
sudo rescape-setup
reboot
```

`rescape-setup` adds `linux-lts` (x86_64) and snapshot tools, adds Flathub with Firefox (unless Arch's is installed) and Text Editor, and replaces
the greetd configuration (the old files are kept as `*.before-rescape`). If `systemd-networkd` manages the network it
stays in charge; otherwise NetworkManager is enabled. To boot `linux-lts`, check the GRUB menu's default.

## Secure Boot

Secure Boot lets a computer start only what it has a key for. Releases after 0.4.0 start with it on. You confirm two keys,
once each, on a blue screen that works with the arrow keys and Enter. With Secure Boot off, none of this appears.

### Starting the USB stick

The first start stops at *Verification failed: (0x1A) Security Violation*. That is expected.

1. Press Enter on **OK**, then any key within ten seconds.
2. Choose **Enroll key from disk**, then the disk **RESCAPE**.
3. Choose **rescape-linux-installer.cer**, at the end of the list.
4. Choose **Continue**, **Yes**, then **Reboot**.
5. Start from the stick again.

Each release has its own key, so a stick with a newer release asks again.

### First start after installing

The installer sees that Secure Boot is on and makes a key that belongs to this computer only. The first restart asks about
it, and waits for you:

1. Choose **Enroll MOK**, **Continue**, then **Yes**.
2. Type the password `linux`. Nothing shows while you type. It is not a secret: it only shows that whoever answers has
   read this.
3. Choose **Reboot**.

Do not switch the computer off at that question: it is asked only once.

New kernels are signed by themselves from then on.

### If you missed the question

If you chose **Continue boot** or switched the computer off, each start stops at *Security Violation*. Do the steps for the
USB stick, but choose the file **rescape-linux.cer**. It is on the disk whose name is a long line starting with `PciRoot`; if
there are several, look in each. No password is needed.

### Turning it on later

On an installed PC, whether from the image or [on an existing Arch Linux](#on-an-existing-arch-linux) with GRUB:

```bash
sudo rescape-setup --secure-boot
```

Restart, turn Secure Boot on in the firmware's setup screen, and answer the blue screen as above. Run the same command
again if [Security](guard.md) says that something is not signed. Snapshots from before you did this hold unsigned kernels
and start only with Secure Boot off.

### What it does and does not do

- It refuses a changed boot loader or kernel, such as one swapped by malware.
- It does not stop someone with the computer in hand from starting another system that Microsoft's key accepts. Disk
  encryption is what protects your files then.
- The first file, Fedora's `shim`, is signed by Microsoft. The key for each image is made while it is built and then
  thrown away. Your computer's own key is in `/var/lib/sbctl` and never leaves it: whoever is administrator there can sign
  with it.
- NVIDIA's driver with Secure Boot on has not been tried.

If the firmware has no way to turn Secure Boot off and refuses the stick without showing the blue screen, it does not
accept Microsoft's key for other systems. Look for a setting named *Microsoft 3rd-party UEFI CA* and turn it on.

## Graphics drivers

The installer and `rescape-setup` find the graphics card and add what it needs:

| Card | Driver |
|---|---|
| Intel, AMD | Mesa, Vulkan and video decoding, all on the image |
| NVIDIA GTX 16, RTX 20 and later | NVIDIA's open driver, downloaded. This also updates the system, because the driver fits one kernel build |
| Older NVIDIA | The built-in `nouveau` driver, which is slower. Arch has no NVIDIA driver for these |

Installed without a network, or changed the card? Run `sudo rescape-setup --drivers` and restart.

## Firewall

The firewall (`firewalld`) is on. It blocks connections that other computers start, except SSH, and only where `sshd` is
running. Things you start yourself are not affected. What this blocks includes finding printers on the local network
and receiving files from a phone or another computer.

To allow a service, for example finding printers and other computers by name (`mdns`):

```bash
sudo firewall-cmd --permanent --add-service=mdns && sudo firewall-cmd --reload
```

`sudo firewall-cmd --list-all` shows what is allowed. `rescape-setup` leaves the firewall off if `ufw`, `nftables` or
`iptables` is already enabled. To turn it off for good, so that `rescape-setup` does not turn it on again:

```bash
sudo systemctl disable --now firewalld && sudo systemctl mask firewalld
```

On a computer installed before the firewall was added, run `sudo rescape-setup` after updating.

## Security check

**Security** in the Start menu shows whether the settings above still hold, and can scan files for known malware. See
[guard.md](guard.md).

## Power

| | On battery | Plugged in |
|---|---|---|
| Power profile | Power saver | Balanced |
| Idle | Dim at 2 minutes, lock at 5, screen off at 6, suspend at 15 | Lock at 5 minutes, screen off at 10 |
| Lid closed | Lock and suspend, unless an external monitor is connected | The same |
| Power button | Suspend | Suspend |
| Low battery | Warning at 10%, power off at 2% | |
| Login screen | Suspend at 10 minutes | Stays on |

Click the battery in the taskbar to change brightness and profile, or to stop the screen going off during a
presentation. The rest is in Settings, Power Manager. Leave its lid and button actions alone: systemd does those
(`/usr/lib/systemd/logind.conf.d/50-rescape.conf`).

## Wallpaper

Open **Settings** from the taskbar, then **Desktop**. Our wallpapers switch between
their light and dark versions with the theme; a picture of your own stays as it is, and the lock screen then shows the
default.

## Update

Choose **Update** in the Start menu. It runs `sudo pacman -Syu` for the system and Rescape Linux, and `flatpak update`
for apps.

**Software** also offers firmware updates, where the computer's maker publishes them for Linux (`fwupd`).

New versions of Rescape Linux come from our own signed package repository on GitHub, which `rescape-setup` adds. It holds
only Rescape Linux and its security check. If GitHub cannot be reached, `pacman -Syu` stops before changing anything; try again later. To stop
using it, so that the system updates without Rescape Linux:

```bash
sudo rescape-setup --no-updates
```

`sudo rescape-setup --updates` turns it on again. Version 0.2.0 and older do not have it: install a newer package by hand
once with `sudo pacman -U <file>`, then run `sudo rescape-setup`. Download only the package for this, not the `.sig` file
beside it: `pacman` refuses the pair until it knows our key.

If the Rescape Linux package then asks for it, run `sudo rescape-setup` again. It does not bring back Firefox or Text
Editor if you removed them, but it does replace the login screen's files in `/etc/greetd`, so copy any edits of your own
first.

## Light and dark

Switch with the button in the taskbar or `Super+T`. Your open apps stay open; one already running may keep its old
colours until you open it again. An app installed from Software gets our colours at the next login or switch.

## Disk space and health

This runs by itself:

- The last 10 snapshots are kept, about five updates. To keep more:
  `sudo snapper -c root set-config NUMBER_LIMIT=20`.
- Each week, all but the last three versions of every downloaded package are deleted.
- Each month, the whole disk is read to find damage. See the result with `sudo btrfs scrub status /`.

Snapshots are on the same disk, so they are not a backup, and they leave out your home folder. Copy your files somewhere
else too.

## When an update breaks something

- Only the desktop: at the login screen, click **Cancel** and pick **Rescape Linux (Labwc fallback)**.
- More than that: choose a snapshot under *Arch Linux snapshots* in the GRUB menu, then `sudo snapper list` and
  `sudo snapper undochange <number>..0` to revert the files. Both have been tried in a test VM, not on real hardware.
- If `pacman` then says it cannot lock the database, the undo brought back the lock of the update it reverted. With no
  `pacman` running, remove it: `sudo rm /var/lib/pacman/db.lck`.

## Your own settings

Files in `~/.config` win over Rescape's defaults. For Wayfire, copy `/usr/share/rescape-linux/wayfire.ini` to
`~/.config/wayfire.ini` and edit the copy.

If an app shows no title bar and no buttons of its own, add a line under `[decoration]` in that copy, with the app's own
name in place of `steam`, and log in again:

```ini
forced_views = app_id is "steam"
```

Mouse, touchpad and keyboard settings are in that file too, because Xfce's windows for them work only on X11. To
scroll the other way on a touchpad, add this line under the `[input]` section that is already there:

```ini
natural_scroll = true
```
