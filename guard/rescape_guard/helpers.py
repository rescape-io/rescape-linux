"""What pkexec runs as root (files/polkit). Each takes a fixed set of words, and nothing else."""

import os
import sys

from . import fixes
from .system import CheckError, System

SCAN_SIGNATURES = ["freshclam", "--stdout", "--no-warnings"]


def require_root():
    if os.geteuid() != 0:
        sys.exit("This runs as root, through pkexec.")


def apply(argv):
    if len(argv) != 2 or argv[0] not in ("fix", "undo") or argv[1] not in fixes.SYSTEM_FIXES:
        print("usage: apply fix|undo <id>", file=sys.stderr)
        return 2
    require_root()
    try:
        fixes.apply(System(), argv[1], undo=argv[0] == "undo")
    except (fixes.FixError, CheckError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


def refresh(argv):
    if argv:
        return 2
    require_root()
    # The service, so that the checks run with the same limits as from the timer.
    os.execv("/usr/bin/systemctl", ["systemctl", "start", "rescape-guard-check.service"])


def signatures(argv):
    if argv:
        return 2
    require_root()
    os.execv("/usr/bin/freshclam", SCAN_SIGNATURES)
