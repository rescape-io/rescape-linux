"""Updates that have been waiting too long."""

import datetime
import re

from ..result import ADVICE, GOOD, PROBLEM, UNKNOWN, Result
from ..status import read_json, write_json
from ..system import CheckError

ADVICE_DAYS = 14
PROBLEM_DAYS = 30
STAMP = re.compile(r"^\[(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4})\]")


def check(system):
    system_days, system_error = system_waiting(system)
    app_days, app_error = apps_waiting(system)
    days = max(system_days, app_days)
    what = "Apps have" if app_days > system_days else "The system has"

    if days >= ADVICE_DAYS:
        state = PROBLEM if days >= PROBLEM_DAYS else ADVICE
        return Result("updates", state, "Updates are waiting",
                      f"{what} had updates waiting for {days} days. Updates fix security holes.",
                      "update", "Update")
    error = system_error or app_error
    if error:
        return Result("updates", UNKNOWN, "Updates", f"Could not look for updates: {error}.")
    return Result("updates", GOOD, "Updates", f"No update has waited {ADVICE_DAYS} days or more.")


def system_waiting(system):
    """Days since the last full update if there is something to update, and what went wrong if anything did."""
    age = days_since_upgrade(system)
    try:
        code, _ = system.run(["checkupdates", "--nocolor"], timeout=600,
                             env={"CHECKUPDATES_DB": f"{system.state_dir}/checkup-db"})
    except CheckError as error:
        code, failure = 1, str(error)
    else:
        failure = "" if code in (0, 2) else "the package list could not be downloaded"
    if code == 2:  # Nothing to update.
        return 0, ""
    if age is None:
        return 0, failure or "there is no record of the last update"
    # When the list could not be downloaded, an old system is still worth saying.
    return age, failure


def days_since_upgrade(system):
    try:
        log = system.read("/var/log/pacman.log")
    except CheckError:
        return None
    upgraded = installed = None
    for line in log.splitlines():
        match = STAMP.match(line)
        if not match:
            continue
        if "starting full system upgrade" in line:
            upgraded = match[1]
        elif "[ALPM] installed " in line:
            installed = match[1]
    # A new installation has never been updated: it is as old as its packages.
    stamp = upgraded or installed
    if not stamp:
        return None
    then = datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%S%z").timestamp()
    return max(0, int((system.now() - then) // 86400))


def apps_waiting(system):
    """Flatpak keeps no date of its own, so note when each waiting update was first seen."""
    try:
        code, out = system.run(["flatpak", "remote-ls", "--system", "--updates", "--columns=application"], timeout=600)
    except CheckError as error:
        if "is not installed" in str(error):
            return 0, ""
        return 0, str(error)
    record = f"{system.state_dir}/apps-waiting.json"
    seen = read_json(record, {})
    if code != 0:
        return oldest(system, seen), "the app list could not be downloaded"
    pending = {line.strip() for line in out.splitlines() if line.strip()}
    seen = {app: seen.get(app, system.now()) for app in pending}
    write_json(record, seen, mode=0o600)
    return oldest(system, seen), ""


def oldest(system, seen):
    return max((int((system.now() - first) // 86400) for first in seen.values()), default=0)
