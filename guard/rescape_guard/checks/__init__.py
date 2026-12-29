"""The checks, as (id, title if it cannot be checked, function). A function returns a Result, or None if the check does
not apply to this computer."""

from . import accounts, disk, firewall, remote_login, restart, screen_lock, secure_boot, sources, updates

# Run as root, by the timer; the answers are kept in status.json for everyone.
SYSTEM_CHECKS = (
    ("updates", "Updates", updates.check),
    ("restart", "Restart", restart.check),
    ("firewall", "Firewall", firewall.check),
    ("remote-login", "Remote login", remote_login.check),
    ("accounts", "Accounts", accounts.check),
    ("sources", "Software sources", sources.check),
    ("disk", "Disk encryption", disk.check),
    ("secure-boot", "Secure Boot", secure_boot.check),
)

# Run in the person's own session, each time they are asked about.
USER_CHECKS = (("screen-lock", "Screen lock", screen_lock.check),)
