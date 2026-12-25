"""Whether others can log in over the network, and how."""

from ..result import GOOD, PROBLEM, Result

UNITS = ("sshd.service", "sshd.socket")
PASSWORD_SETTINGS = ("passwordauthentication yes", "kbdinteractiveauthentication yes")


def units_in(system, state):
    """The SSH units that are "active" or "enabled"."""
    return [unit for unit in UNITS if system.run(["systemctl", f"is-{state}", "--quiet", unit])[0] == 0]


def check(system):
    if not units_in(system, "active") and not units_in(system, "enabled"):
        return Result("remote-login", GOOD, "Remote login", "Off.")
    settings = system.output(["sshd", "-T"]).lower().splitlines()
    if any(line in settings for line in PASSWORD_SETTINGS):
        return Result("remote-login", PROBLEM, "Remote login accepts passwords",
                      "Anyone who can reach this computer can try to guess a password over SSH.",
                      "ssh-off", "Turn off remote login")
    return Result("remote-login", GOOD, "Remote login", "On, and only with keys.")
