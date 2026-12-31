# Security check

Rescape Guard comes with Rescape Linux. It looks at the computer's security settings after each start and once a day, says in
plain words what is wrong, and fixes what is safe to fix. Open **Security** from the Start menu or from Settings.

The shield at the top shows the worst state found, and the ring around it has one piece for each check. A check that
could not be made is shown as **Not checked**, never as good. A notification comes once when something gets worse.

## What it checks

| Check | It says something when | What the button does |
|---|---|---|
| Updates | Updates have waited 14 days (advice) or 30 days (problem) | Runs the update |
| Restart | A new system version is installed but not running | |
| Firewall | It is off, or lets in more than usual | Turns it on. Extra openings are only listed |
| Remote login | SSH is on and accepts passwords | Turns remote login off; **Undo** turns it on again |
| Accounts | An account has no password, a second account has full control, or an administrator was added | **I did this** accepts a new administrator |
| Software sources | Signature checks are relaxed, or software comes from other places | |
| Screen lock | The screen would not lock by itself | Turns it on |
| Disk encryption | The disk is not encrypted | |
| Secure Boot | Only on a computer [set up for it](install.md#secure-boot): it is off, or checks nothing; a kernel or boot loader is unsigned, missing or changed, or the key was not accepted, so that the next start may fail. Snapshots with an unsigned kernel are advice | |

Changing a system setting asks for an administrator's password. Turning the screen lock on and looking again do not. A
firewall that was masked, or another firewall you turned on, is left alone.

Advice can be hidden, and is then kept under **Hidden**. A problem cannot.

## Scan for malware

The **Scan** page checks Downloads, a folder or a USB stick with [ClamAV](https://www.clamav.net). It is not installed
until you ask there, needs about 180 MB plus its signatures, and runs only when you scan. On a new installation,
update the computer once first. It updates its signatures first,
reads your files without network access, and never removes anything by itself. You can move a file it found to the Trash.

It finds malware it already knows, much of it made for Windows. A scan that finds nothing does not prove that a file is
safe, and very large files are only partly checked.

## Kernel settings

It also sets a few kernel settings, in `/usr/lib/sysctl.d/60-rescape-guard.conf`: kernel addresses are hidden, the
running kernel cannot be swapped for another, the kernel's BPF compiler is hardened, old terminal drivers do not load by
themselves, network redirects are ignored, and `/tmp` tricks are blocked. To change one, set it in a file of your own in
`/etc/sysctl.d`. The one for swapping the kernel (`kernel.kexec_load_disabled`) can only be undone by a restart.

## In a terminal

```bash
rescape-guard status
```

`rescape-guard fix <id>`, `undo <id>`, `hide <id>` and `refresh` do what the buttons do. `status --json` gives the same
answers to a program.

## Turn it off

This stops the daily check:

```bash
sudo systemctl mask --now rescape-guard-check.timer
```

## What it is not

It checks settings. It does not watch running programs, and it cannot tell whether someone has already broken in. It does
not list known vulnerabilities: Arch's list has gaps, so an empty result would mislead. Waiting updates are what it
reports instead.
