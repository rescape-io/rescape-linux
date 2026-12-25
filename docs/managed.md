# Managed computers

For an administrator who looks after several Rescape Linux computers. Ansible sets them up over SSH from your own
computer. There is no server to run. Read [testing.md](testing.md) first for what has been tried.

## What it sets

| | By default | Variable |
|---|---|---|
| Accounts | Creates the people you list, without `sudo`, and locks the ones who left | `rescape_users`, `rescape_leavers` |
| SSH | Keys only, no root login | `rescape_ssh_keys_only` |
| Passwords | At least 12 characters when changed with `passwd` | `rescape_password_min_length` (0 = Arch's rules) |
| Screen lock | After 300 seconds | `rescape_lock_after_seconds` (0 = Rescape Linux's own) |
| Power settings | Locked, presentation mode included | `rescape_lock_power_settings` |
| Firefox | No telemetry, no default browser question | `rescape_firefox_policies` ([the list](https://mozilla.github.io/policy-templates/)) |
| Apps | Any | `rescape_allowed_apps`: Flatpak IDs allowed from Flathub. Apps already installed stay allowed, so they keep updating |
| Audit log | Off | `rescape_audit`: records changes to accounts, `sudo`, SSH settings and kernel modules |

The last step reports each computer's version, whether its disk is encrypted and its firewall is on, and whether it needs
a restart. Turning a setting off or back to 0 takes it away again at the next run.

## Prepare a computer

Install it with **Encrypt system** ticked ([install.md](install.md)). The account made by the installer is the
administrator. On the computer:

```bash
sudo pacman -Syu openssh python
```

```bash
sudo systemctl enable --now sshd
```

From your own computer, add your SSH key to that account:

```bash
ssh-copy-id admin@192.0.2.11
```

The firewall lets SSH in.

## Run it

Your computer needs `ansible` and a clone of this repository. Copy `ansible/inventory.example.yml` to a **private**
repository, since it names your computers and people, and fill it in. Keep password hashes in Ansible Vault.

```bash
ansible-playbook -i ../our-computers/inventory.yml ansible/site.yml --ask-become-pass --ask-vault-pass
```

Run it again after any change. A password that a person has changed is kept.

- **Someone joins:** add them to `rescape_users`.
- **Someone leaves:** move their name to `rescape_leavers`. The account is locked and logged out, and their files stay.
  Change any shared password they knew. The disk encryption password is separate and is not changed by this.

## Update

```bash
ansible-playbook -i ../our-computers/inventory.yml ansible/update.yml --ask-become-pass
```

This updates the system, Rescape Linux and the apps: one computer first, and the others only if that one succeeds. Add
`-e rescape_reboot=true` to restart those that need it, which closes whatever people have open. It tells you where
`sudo rescape-setup` has to run again.

## Limits

- These are settings, not protection against a determined user. Someone can still stop their own lock service, or add
  their own Flatpak source and install apps for themselves only.
- A computer that is off or away from your network is not reached. Run the playbook again when it is back.
- The lock time applies from each person's next login.
- To remove accounts and files for good, do it by hand: the playbook never deletes them.
