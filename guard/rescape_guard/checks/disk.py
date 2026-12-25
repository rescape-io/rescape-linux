"""Whether a lost or stolen computer gives away its files."""

from ..result import ADVICE, GOOD, Result
from ..system import CheckError


def check(system):
    source = system.output(["findmnt", "-nvo", "SOURCE", "/"]).strip()
    types = system.output(["lsblk", "-nso", "TYPE", source]).split()
    if not types:
        raise CheckError("the disk could not be identified")
    if "crypt" in types:
        return Result("disk", GOOD, "Disk encryption", "On.")
    return Result("disk", ADVICE, "The disk is not encrypted",
                  "Someone who takes this computer can read its files. Encryption is chosen when installing "
                  "(Encrypt system), so turning it on means installing again.", notify=False)
