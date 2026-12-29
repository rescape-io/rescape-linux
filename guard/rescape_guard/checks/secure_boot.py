"""Whether a computer set up for Secure Boot (rescape-setup --secure-boot) will still start with it."""

import json

from ..result import ADVICE, GOOD, PROBLEM, Result
from ..system import CheckError

KEY = "/var/lib/sbctl/keys/db/db.pem"


def find(system, folders, *where):
    folders = [folder for folder in folders if system.exists(folder)]
    return system.output(["find", *folders, *where]).split() if folders else []


def unsigned(system, files):
    """Those of the files that this computer's key has not signed."""
    # sbctl otherwise shuts itself out of files that it has not signed before.
    try:
        found = json.loads(system.output(["sbctl", "--disable-landlock", "verify", "--json", *files]))
    except ValueError:
        raise CheckError("sbctl gave no answer") from None
    if not isinstance(found, list):  # "null": it could not read a file.
        raise CheckError("sbctl could not read a file")
    states = {entry["file_name"]: entry["is_signed"] for entry in found}
    if set(states) != set(files) or not set(states.values()) <= {0, 1}:
        raise CheckError("sbctl left out a file")
    return sorted(name for name, signed in states.items() if not signed)


def check(system):
    if not system.exists(KEY):
        return None  # Never set up. Many computers are not, and nobody is nagged about it.
    state = system.output(["mokutil", "--sb-state"])
    if "SecureBoot disabled" in state:
        return Result("secure-boot", ADVICE, "Secure Boot is off",
                      "This computer is set up for it. Turn it on in the firmware's setup screen.", notify=False)
    if "SecureBoot enabled" not in state:
        raise CheckError("the firmware did not say whether it is on")
    # Only our own boot loader and its copy: another system's is signed with another key.
    loaders = find(system, ("/boot/efi/EFI", "/efi/EFI", "/boot/EFI"), "-mindepth", "2", "-maxdepth", "2", "(",
                   "-ipath", "*/EFI/Rescape*/grubx64.efi", "-o", "-ipath", "*/EFI/BOOT/grubx64.efi", ")")
    kernels = find(system, ("/boot",), "-maxdepth", "1", "-name", "vmlinuz-*")
    if not loaders or not kernels:
        raise CheckError("no boot loader or no kernel was found")
    refused = unsigned(system, loaders + kernels)
    if refused:
        return Result("secure-boot", PROBLEM, "This computer may not start next time",
                      f"Secure Boot is on, and it would refuse {', '.join(refused)}, which is not signed. Before "
                      "restarting, open a terminal and run: sudo rescape-setup --secure-boot")
    # The start-up menu offers each snapshot with the kernel it holds.
    kernels = find(system, ("/.snapshots",), "-mindepth", "4", "-maxdepth", "4", "-path", "*/snapshot/boot/vmlinuz-*")
    refused = unsigned(system, kernels) if kernels else []
    if refused:
        numbers = sorted({int(name.split("/")[2]) for name in refused})
        return Result("secure-boot", ADVICE, "Some snapshots start only with Secure Boot off",
                      f"The computer itself starts. Snapshots with an unsigned kernel: {', '.join(map(str, numbers))}. "
                      "They are from before Secure Boot was set up, and go away as new ones are made.", notify=False)
    return Result("secure-boot", GOOD, "Secure Boot", "On, and everything this computer starts from is signed.")
