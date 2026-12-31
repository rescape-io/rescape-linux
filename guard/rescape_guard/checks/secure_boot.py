"""Whether a computer set up for Secure Boot (rescape-setup --secure-boot) will still start with it."""

import json
import os

from ..result import ADVICE, GOOD, PROBLEM, Result
from ..system import CheckError

KEY = "/var/lib/sbctl/keys/db/db.pem"
SHIM = "/usr/lib/rescape-secureboot/shimx64.efi"
CERTIFICATE = "rescape-linux.cer"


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


def differs(system, file):
    """Whether shim, which the firmware starts first, is another one than ours. Microsoft signed it, not our key."""
    code, _ = system.run(["cmp", "-s", SHIM, file])
    if code not in (0, 1):
        raise CheckError(f"cannot compare {file}")
    return code == 1


def accepted(system, certificate):
    """Whether shim takes what this computer's key has signed. It asked once, on the blue screen."""
    _, answer = system.run(["mokutil", "--test-key", certificate])
    if "is already enrolled" in answer:
        return True
    if "is not enrolled" in answer or "in the enrollment request" in answer:
        return False
    raise CheckError("mokutil did not say whether this computer's key is accepted")


def check(system):
    if not system.exists(KEY):
        return None  # Never set up. Many computers are not, and nobody is nagged about it.
    state = system.output(["mokutil", "--sb-state"])
    off = "SecureBoot disabled" in state
    if not off and "SecureBoot enabled" not in state:
        raise CheckError("the firmware did not say whether it is on")
    # Only our own boot loader and its copy: another system's is signed with another key.
    loaders = find(system, ("/boot/efi/EFI", "/efi/EFI", "/boot/EFI"), "-mindepth", "2", "-maxdepth", "2", "(",
                   "-ipath", "*/EFI/Rescape*/grubx64.efi", "-o", "-ipath", "*/EFI/BOOT/grubx64.efi", ")")
    kernels = find(system, ("/boot",), "-maxdepth", "1", "-name", "vmlinuz-*")
    folders = [os.path.dirname(loader) for loader in loaders]
    shims = [f"{folder}/shimx64.efi" for folder in folders if os.path.basename(folder).upper() != "BOOT"]
    if not shims and not system.exists(SHIM):
        return None  # The key is someone's own, for a setup that is not ours.
    if not shims or not kernels:
        raise CheckError("no boot loader or no kernel was found")
    # Where the firmware looks when it has forgotten its list. The setup always puts a copy of both there.
    roots = sorted({os.path.dirname(folder) for folder in folders})
    spares = [f"{root}/BOOT" for root in roots]

    # While it is off, the computer starts all the same, but must not be told to turn it on.
    before = "Before turning it on" if off else "Before restarting"
    state_now, title = (ADVICE, "Secure Boot is off, and not ready to be turned on") if off else (
        PROBLEM, "This computer may not start next time")
    refused = [shim for shim in shims if not system.exists(shim)] + unsigned(system, loaders + kernels)
    if refused:
        return Result("secure-boot", state_now, title,
                      f"Secure Boot refuses what is not signed. Missing or not signed: {', '.join(refused)}. "
                      f"{before}, open a terminal and run: sudo rescape-setup --secure-boot",
                      notify=not off)
    if not all(accepted(system, f"{os.path.dirname(root)}/{CERTIFICATE}") for root in roots):
        return Result("secure-boot", state_now, title,
                      f"This computer's key has not been accepted yet. {before}, open a terminal and run: "
                      "sudo rescape-setup --secure-boot. Then restart and answer the blue screen as it says.",
                      notify=not off)
    other = [f"{spare}/grubx64.efi" for spare in spares if not system.exists(f"{spare}/grubx64.efi")]
    other += [shim for shim in shims + [f"{spare}/BOOTX64.EFI" for spare in spares]
              if not system.exists(shim) or differs(system, shim)]
    if other:
        return Result("secure-boot", ADVICE, "Renew the start-up files",
                      f"Missing, damaged, or not the version that came with the last update: {', '.join(other)}. "
                      "Open a terminal and run: sudo rescape-setup --secure-boot", notify=not off)
    if off:
        return Result("secure-boot", ADVICE, "Secure Boot is off",
                      "This computer is set up for it. Turn it on in the firmware's setup screen.", notify=False)
    if "validation is disabled" in state:
        return Result("secure-boot", ADVICE, "Secure Boot does not check what starts",
                      "It is on, but was told to let everything through. Open a terminal and run: "
                      "sudo mokutil --enable-validation. Then restart and answer the blue screen.")
    # The start-up menu offers each snapshot with the kernel it holds.
    kernels = find(system, ("/.snapshots",), "-mindepth", "4", "-maxdepth", "4", "-path", "*/snapshot/boot/vmlinuz-*")
    refused = unsigned(system, kernels) if kernels else []
    if refused:
        numbers = sorted({int(name.split("/")[2]) for name in refused})
        return Result("secure-boot", ADVICE, "Some snapshots start only with Secure Boot off",
                      f"The computer itself starts. Snapshots with an unsigned kernel: {', '.join(map(str, numbers))}. "
                      "They are from before Secure Boot was set up, and go away as new ones are made.", notify=False)
    return Result("secure-boot", GOOD, "Secure Boot", "On, and the boot loader and every kernel are signed.")
