"""Whether a computer set up for Secure Boot (rescape-setup --secure-boot) will still start with it."""

import json

from ..result import ADVICE, GOOD, PROBLEM, Result
from ..system import CheckError

KEY = "/var/lib/sbctl/keys/db/db.pem"


def answer(system, argv):
    try:
        found = json.loads(system.output(argv))
    except ValueError:
        raise CheckError("sbctl gave no answer") from None
    if not isinstance(found, list):  # "null": it could not read a file.
        raise CheckError("sbctl could not read a file")
    return found


def unsigned_files(system):
    """What the computer starts from and this computer's key has not signed: boot loader copies and kernels."""
    files = {entry["file"] for entry in answer(system, ["sbctl", "list-files", "--json"])}
    files.update(system.output(["find", "/boot", "-maxdepth", "1", "-name", "vmlinuz-*"]).split())
    if not files:
        raise CheckError("no boot loader or kernel was found")
    # sbctl otherwise shuts itself out of files that it has not signed before.
    states = {entry["file_name"]: entry["is_signed"]
              for entry in answer(system, ["sbctl", "--disable-landlock", "verify", "--json", *sorted(files)])}
    if set(states) != files:
        raise CheckError("sbctl left out a file")
    if 1 not in states.values() and 0 not in states.values():
        raise CheckError("no boot loader or kernel could be read")
    return sorted(name for name, signed in states.items() if signed == 0)  # -1: a kernel that was removed.


def check(system):
    if not system.exists(KEY):
        return None  # Never set up. Many computers are not, and nobody is nagged about it.
    state = system.output(["mokutil", "--sb-state"])
    if "SecureBoot disabled" in state:
        return Result("secure-boot", ADVICE, "Secure Boot is off",
                      "This computer is set up for it. Turn it on in the firmware's setup screen.", notify=False)
    if "SecureBoot enabled" not in state:
        raise CheckError("the firmware did not say whether it is on")
    unsigned = unsigned_files(system)
    if unsigned:
        return Result("secure-boot", PROBLEM, "This computer may not start next time",
                      f"Secure Boot is on, and it would refuse {', '.join(unsigned)}, which is not signed. Before "
                      "restarting, open a terminal and run: sudo rescape-setup --secure-boot")
    return Result("secure-boot", GOOD, "Secure Boot", "On, and everything this computer starts from is signed.")
