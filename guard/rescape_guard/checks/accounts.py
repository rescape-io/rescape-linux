"""Accounts that should not be as they are."""

from ..result import GOOD, PROBLEM, Result
from ..status import read_json, write_json

NO_LOGIN = ("/usr/bin/nologin", "/usr/sbin/nologin", "/sbin/nologin", "/bin/false", "/usr/bin/false")


def table(system, path):
    return [line.split(":") for line in system.read(path).splitlines() if line and not line.startswith("#")]


def administrators(system):
    """The people in the wheel group, which may use sudo."""
    for fields in table(system, "/etc/group"):
        if fields[0] == "wheel":
            members = {name for name in fields[3].split(",") if name}
            members.update(user[0] for user in table(system, "/etc/passwd") if user[3] == fields[2])
            return members - {"root"}
    return set()


def baseline_path(system):
    return f"{system.state_dir}/administrators.json"


def check(system):
    passwd = table(system, "/etc/passwd")
    open_accounts = {fields[0] for fields in table(system, "/etc/shadow") if len(fields) > 1 and fields[1] == ""}
    can_log_in = {user[0] for user in passwd if user[6] not in NO_LOGIN}

    current = administrators(system)
    known = read_json(baseline_path(system), {}).get("names")
    if known is None:  # The first look: these are the ones the person set up.
        known = sorted(current)
    # Forget who left, so that coming back is noticed.
    write_json(baseline_path(system), {"names": sorted(set(known) & current)}, mode=0o600)

    # status.json is readable by everyone, so it names no accounts.
    if open_accounts & can_log_in:
        return Result("accounts", PROBLEM, "An account has no password",
                      "Anyone at this computer can use it. Set one with: sudo passwd <name>")
    if any(user[2] == "0" and user[0] != "root" for user in passwd):
        return Result("accounts", PROBLEM, "A second account has full control",
                      "An account besides root has the ID 0. See: getent passwd | grep ':0:'")
    if current - set(known):
        return Result("accounts", PROBLEM, "A new administrator account",
                      "Someone can now change the whole system who could not before. See: getent group wheel",
                      "accept-administrators", "I did this")
    return Result("accounts", GOOD, "Accounts", "Every account has a password, and no new administrator.")
