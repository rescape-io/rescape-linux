"""Whether the screen locks when the person walks away."""

from ..result import GOOD, PROBLEM, Result


def check(system):
    def unit(*argv):
        return system.run(["systemctl", "--user", *argv])[0] == 0

    # Only inside a Rescape Linux desktop session: other desktops lock in their own way.
    if not unit("is-active", "--quiet", "graphical-session.target") or not unit("cat", "rescape-idle.service"):
        return None
    if unit("is-active", "--quiet", "rescape-idle.service"):
        return Result("screen-lock", GOOD, "Screen lock", "The screen locks when you are away.")
    return Result("screen-lock", PROBLEM, "The screen does not lock",
                  "Anyone can use this computer while you are away.", "screen-lock", "Turn on")
