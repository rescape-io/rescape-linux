"""The rescape-guard command."""

import argparse
import json
import os
import shutil
import subprocess
import sys

from . import fixes, notify, status, userdata
from .checks import SYSTEM_CHECKS, USER_CHECKS
from .result import GOOD, Result
from .system import STATE_DIR, System

LABELS = {"good": "Good", "advice": "Advice", "problem": "Problem", "unknown": "Unchecked"}


def status_file(system):
    return os.path.join(system.state_dir, "status.json")


def check_system(system):
    """Run the system checks and keep the answers. Root only."""
    data = status.document(status.run_checks(system, SYSTEM_CHECKS), system.now())
    status.write_json(status_file(system), data)
    return data


def current(system):
    """The last system results with this session's checks, and when the system was looked at (or None)."""
    data = status.read_json(status_file(system), {})
    results = status.results_from(data) + status.run_checks(system, USER_CHECKS)
    results.sort(key=lambda result: status.ORDER.index(result.state))
    return results, data.get("checked") if status.results_from(data) else None


def show(system, as_json):
    results, checked = current(system)
    hidden = userdata.hidden()
    if as_json:
        items = [dict(result.as_dict(), hidden=result.id in hidden) for result in results]
        print(json.dumps({"format": status.FORMAT, "checked": checked, "results": items}, indent=1))
        return 0
    print(f"Last checked: {checked or 'not yet. Run: rescape-guard refresh'}")
    for result in results:
        if result.id in hidden and result.state != GOOD:
            continue
        print(f"{LABELS[result.state]:10}{result.title} [{result.id}]")
        if result.state != GOOD:
            print(f"{'':10}{result.detail}")
            if result.fix:
                print(f"{'':10}Fix: rescape-guard fix {result.fix}")
    return 0


HELPERS = "/usr/lib/rescape-guard"


def as_root(helper, *words):
    """Run one of our helpers through pkexec, which asks for a password where the policy says so."""
    return subprocess.run(["pkexec", f"{HELPERS}/{helper}", *words], check=False).returncode


def fix(fix_id, undo=False):
    if fix_id in fixes.SYSTEM_FIXES:
        return as_root("apply", "undo" if undo else "fix", fix_id)
    if undo:
        print("This cannot be undone here.", file=sys.stderr)
        return 2
    if fix_id == "screen-lock":
        return subprocess.run(["systemctl", "--user", "start", "rescape-idle.service"], check=False).returncode
    if fix_id == "update":
        if shutil.which("rescape-update"):
            return subprocess.run(["rescape-update"], check=False).returncode
        print("Update with: sudo pacman -Syu")
        return 0
    print(f"No fix is called {fix_id}.", file=sys.stderr)
    return 2


def parser():
    top = argparse.ArgumentParser(prog="rescape-guard", description="Check this computer's security settings.")
    commands = top.add_subparsers(dest="command", metavar="command")
    commands.add_parser("status", help="show what the checks found").add_argument("--json", action="store_true")
    commands.add_parser("check", help="run the system checks now (as root)")
    commands.add_parser("refresh", help="check the computer again")
    commands.add_parser("notify", help="announce what got worse (run by the desktop session)")
    for name, text in (("fix", "put something right"), ("undo", "take a fix back"), ("hide", "stop showing a piece of advice"), ("unhide", "show it again")):
        commands.add_parser(name, help=text).add_argument("id")
    return top


def main(argv=None):
    args = parser().parse_args(argv)
    system = System()
    if args.command in (None, "status"):
        return show(system, getattr(args, "json", False))
    if args.command == "check":
        if os.geteuid() != 0:
            print(f"Only root can write {STATE_DIR}. Run: rescape-guard refresh", file=sys.stderr)
            return 1
        check_system(system)
        return 0
    if args.command == "notify":
        return notify.run(current(system)[0])
    if args.command == "refresh":
        return as_root("refresh")
    if args.command in ("fix", "undo"):
        return fix(args.id, undo=args.command == "undo")
    if args.command in ("hide", "unhide"):
        known = {check_id for check_id, _, _ in SYSTEM_CHECKS + USER_CHECKS}
        if args.id not in known:
            print(f"No check is called {args.id}.", file=sys.stderr)
            return 2
        hide = args.command == "hide"
        if hide and any(r.id == args.id and r.state == "problem" for r in current(system)[0]):
            print("A problem cannot be hidden, only advice.", file=sys.stderr)
            return 2
        userdata.set_hidden(args.id, hide)
        return 0
    return 2
