"""The things that can be put right. Only these, named by a fixed id: nothing a caller sends is run."""

from . import status
from .checks import SYSTEM_CHECKS, accounts, firewall, remote_login
from .result import ORDER
from .status import read_json, write_json


class FixError(Exception):
    """Why nothing, or not everything, was changed."""


def change(system, argv, timeout=600):
    code, _ = system.run(argv, timeout=timeout)
    if code != 0:
        raise FixError(f"{' '.join(argv)} failed ({code}).")


def firewall_on(system):
    other = firewall.other_firewall(system)
    if other:
        raise FixError(f"{other} is in charge of the firewall. Nothing was changed.")
    if firewall.masked(system):
        raise FixError("firewalld is masked, so someone turned it off on purpose. Nothing was changed.")
    change(system, ["systemctl", "enable", "--now", "firewalld.service"])


def ssh_undo_path(system):
    return f"{system.state_dir}/remote-login.json"


def ssh_off(system):
    before = {state: remote_login.units_in(system, state) for state in ("active", "enabled")}
    units = sorted(set(before["active"]) | set(before["enabled"]))
    if not units:
        return
    write_json(ssh_undo_path(system), before, mode=0o600)
    change(system, ["systemctl", "disable", "--now", *units])


def ssh_on_again(system):
    before = read_json(ssh_undo_path(system), {})
    enabled = [unit for unit in before.get("enabled", []) if unit in remote_login.UNITS]
    active = [unit for unit in before.get("active", []) if unit in remote_login.UNITS]
    if not enabled and not active:
        raise FixError("Rescape Guard did not turn remote login off, so there is nothing to undo.")
    if enabled:
        change(system, ["systemctl", "enable", *enabled])
    if active:
        change(system, ["systemctl", "start", *active])


def accept_administrators(system):
    write_json(accounts.baseline_path(system), {"names": sorted(accounts.administrators(system))}, mode=0o600)


def install_scanner(system):
    # Without -y: a partial upgrade is not supported on Arch.
    code, _ = system.run(["pacman", "-S", "--needed", "--noconfirm", "clamav"], timeout=1800)
    if code != 0:
        raise FixError("ClamAV could not be installed. Update the system, then try again.")


# Run as root: fix id -> (what it does, how to undo it or None, the check to run again or None).
SYSTEM_FIXES = {
    "firewall-on": (firewall_on, None, "firewall"),
    "ssh-off": (ssh_off, ssh_on_again, "remote-login"),
    "accept-administrators": (accept_administrators, None, "accounts"),
    "install-scanner": (install_scanner, None, None),
}


def look_again(system, check_id):
    """Run one check and put its answer into status.json, so that a fix shows at once."""
    path = f"{system.state_dir}/status.json"
    data = read_json(path, {})
    results = status.results_from(data)
    if not results:
        return
    fresh = status.run_checks(system, [item for item in SYSTEM_CHECKS if item[0] == check_id])
    results = [result for result in results if result.id != check_id] + fresh
    results.sort(key=lambda result: ORDER.index(result.state))
    data["results"] = [result.as_dict() for result in results]
    write_json(path, data)


def apply(system, fix_id, undo=False):
    if fix_id not in SYSTEM_FIXES:
        raise FixError("No such fix.")
    fix, reverse, check_id = SYSTEM_FIXES[fix_id]
    action = reverse if undo else fix
    if action is None:
        raise FixError("This cannot be undone here.")
    try:
        action(system)
    finally:
        if check_id:
            look_again(system, check_id)
