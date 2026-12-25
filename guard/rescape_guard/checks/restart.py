"""A kernel update that waits for a restart."""

from ..result import ADVICE, GOOD, Result


def check(system):
    # An update removes the modules of the kernel that is still running.
    if system.exists(f"/usr/lib/modules/{system.kernel()}"):
        return Result("restart", GOOD, "Restart", "No restart is due.")
    return Result("restart", ADVICE, "Restart to finish updating",
                  "The new system version is installed but not running yet. Restart when you can.")
