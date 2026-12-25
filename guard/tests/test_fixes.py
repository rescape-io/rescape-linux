import unittest

from fake import NOW, FakeSystem
from rescape_guard import cli, fixes, helpers, status
from rescape_guard.checks import firewall
from rescape_guard.result import Result


def units(on):
    return {f"systemctl is-{state} --quiet {unit}": (0 if unit in on else 1, "")
            for state in ("active", "enabled") for unit in ("sshd.service", "sshd.socket")}


class Fixes(unittest.TestCase):
    def test_only_known_ids(self):
        for word in ("../x", "/bin/sh", "rm -rf /", "update"):
            with self.assertRaises(fixes.FixError):
                fixes.apply(FakeSystem(), word)

    def test_helper_refuses_anything_else(self):
        for argv in ([], ["fix"], ["run", "ssh-off"], ["fix", "nope"], ["fix", "ssh-off", "extra"]):
            self.assertEqual(helpers.apply(argv), 2)
        self.assertEqual(helpers.refresh(["x"]), 2)
        self.assertEqual(helpers.signatures(["x"]), 2)

    def test_ssh_off_and_back(self):
        system = FakeSystem(units({"sshd.service"}))
        system.commands["systemctl disable --now sshd.service"] = (0, "")
        system.commands["systemctl enable sshd.service"] = (0, "")
        system.commands["systemctl start sshd.service"] = (0, "")
        fixes.apply(system, "ssh-off")
        fixes.apply(system, "ssh-off", undo=True)
        self.assertEqual([line for line in system.ran if " is-" not in line],
                         ["systemctl disable --now sshd.service", "systemctl enable sshd.service",
                          "systemctl start sshd.service"])

    def test_nothing_to_undo(self):
        with self.assertRaises(fixes.FixError):
            fixes.apply(FakeSystem(), "ssh-off", undo=True)

    def test_firewall_left_alone(self):
        commands = {f"systemctl is-enabled --quiet {unit}": (0 if unit == "ufw.service" else 1, "")
                    for unit in firewall.OTHERS}
        system = FakeSystem(commands)
        with self.assertRaises(fixes.FixError):
            fixes.apply(system, "firewall-on")
        self.assertNotIn("systemctl enable --now firewalld.service", system.ran)

    def test_a_fix_shows_at_once(self):
        system = FakeSystem(units(set()))
        path = cli.status_file(system)
        status.write_json(path, status.document([Result("remote-login", "problem", "x"),
                                                 Result("disk", "good", "y")], NOW))
        fixes.apply(system, "ssh-off")
        states = {r.id: r.state for r in status.results_from(status.read_json(path, {}))}
        self.assertEqual(states, {"remote-login": "good", "disk": "good"})


if __name__ == "__main__":
    unittest.main()
