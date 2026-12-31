import datetime
import json
import unittest

from fake import NOW, FakeSystem
from rescape_guard.checks import accounts, disk, firewall, remote_login, restart, screen_lock, secure_boot, sources, updates
from rescape_guard.system import CheckError


def log(days_ago, message="starting full system upgrade"):
    then = datetime.datetime.fromtimestamp(NOW - days_ago * 86400, datetime.timezone.utc)
    return f"[{then:%Y-%m-%dT%H:%M:%S%z}] [PACMAN] {message}\n"


class Updates(unittest.TestCase):
    def system(self, days_ago, code, apps=(0, "")):
        return FakeSystem({"checkupdates --nocolor": (code, ""),
                           "flatpak remote-ls --system --updates --columns=application": apps},
                          {"/var/log/pacman.log": log(days_ago)})

    def test_states_by_age(self):
        for days, state in ((3, "good"), (14, "advice"), (30, "problem")):
            with self.subTest(days=days):
                self.assertEqual(updates.check(self.system(days, 0)).state, state)

    def test_nothing_to_update_is_good_however_old(self):
        self.assertEqual(updates.check(self.system(90, 2)).state, "good")

    def test_offline_and_recent_is_not_good(self):
        self.assertEqual(updates.check(self.system(3, 1)).state, "unknown")

    def test_offline_and_old_is_still_said(self):
        self.assertEqual(updates.check(self.system(40, 1)).state, "problem")

    def test_no_log_is_unknown(self):
        system = FakeSystem({"checkupdates --nocolor": (0, "")}, {})
        self.assertEqual(updates.check(system).state, "unknown")

    def test_new_installation_counts_from_its_packages(self):
        system = FakeSystem({"checkupdates --nocolor": (0, "")},
                            {"/var/log/pacman.log": log(20, "x").replace("[PACMAN] x", "[ALPM] installed a (1)")})
        self.assertEqual(updates.check(system).state, "advice")

    def test_app_update_ages_from_when_it_was_first_seen(self):
        system = self.system(1, 2, apps=(0, "org.example.App\n"))
        self.assertEqual(updates.check(system).state, "good")
        system.now = lambda: NOW + 15 * 86400
        result = updates.check(system)
        self.assertEqual(result.state, "advice")
        self.assertIn("Apps", result.detail)


class SecureBoot(unittest.TestCase):
    GRUB, KERNEL = "/boot/efi/EFI/Rescape_Linux/grubx64.efi", "/boot/vmlinuz-linux-lts"

    SHIM, SPARE = "/boot/efi/EFI/Rescape_Linux/shimx64.efi", "/boot/efi/EFI/BOOT/BOOTX64.EFI"
    BOTH = (GRUB, "/boot/efi/EFI/BOOT/grubx64.efi")
    OLD, NEW = "/.snapshots/3/snapshot/boot/vmlinuz-linux-lts", "/.snapshots/12/snapshot/boot/vmlinuz-linux-lts"

    def system(self, state="SecureBoot enabled\n", signed=(1, 1, 1), verified=None, loaders=BOTH, snapshots=None,
               shims=None, key="already enrolled"):
        def answer(files, states):
            return json.dumps([{"file_name": n, "is_signed": s} for n, s in zip(files, states)])

        verify = "sbctl --disable-landlock verify --json "
        files = [*loaders, self.KERNEL]
        commands = {
            "mokutil --sb-state": (0, state),
            "mokutil --test-key /boot/efi/rescape-linux.cer": (1, f"/boot/efi/rescape-linux.cer is {key}\n"),
            "find /boot/efi/EFI -mindepth 2 -maxdepth 2 ( -ipath */EFI/Rescape*/grubx64.efi -o "
            "-ipath */EFI/BOOT/grubx64.efi )": (0, "\n".join(loaders) + "\n"),
            "find /boot -maxdepth 1 -name vmlinuz-*": (0, self.KERNEL + "\n"),
            verify + " ".join(files): (0, answer(files, signed) if verified is None else verified),
        }
        there = dict.fromkeys((secure_boot.KEY, secure_boot.SHIM, "/boot", "/boot/efi/EFI", *loaders), "")
        for shim, code in ({self.SHIM: 0, self.SPARE: 0} if shims is None else shims).items():
            there[shim] = ""
            commands[f"cmp -s {secure_boot.SHIM} {shim}"] = (code, "")
        if snapshots is not None:
            there["/.snapshots"] = ""
            kernels = [self.OLD, self.NEW][:len(snapshots)]
            commands["find /.snapshots -mindepth 4 -maxdepth 4 -path */snapshot/boot/vmlinuz-*"] = (
                0, "\n".join(kernels) + "\n")
            commands[verify + " ".join(kernels)] = (0, answer(kernels, snapshots))
        return FakeSystem(commands, there)

    def test_never_set_up_says_nothing(self):
        self.assertIsNone(secure_boot.check(FakeSystem()))

    def test_on_and_signed_is_good(self):
        self.assertEqual(secure_boot.check(self.system()).state, "good")

    def test_someone_elses_key_says_nothing(self):
        system = self.system(loaders=())
        del system.files[secure_boot.SHIM]
        self.assertIsNone(secure_boot.check(system))

    def test_off_says_turn_it_on_only_when_ready(self):
        off = "SecureBoot disabled\n"
        result = secure_boot.check(self.system(off))
        self.assertEqual((result.state, result.notify), ("advice", False))
        self.assertIn("Turn it on", result.detail)
        for system in (self.system(off, signed=(0, 1, 1)), self.system(off, signed=(1, 1, 0)),
                       self.system(off, shims={self.SPARE: 0}), self.system(off, key="not enrolled"),
                       self.system(off, shims={self.SHIM: 1, self.SPARE: 0}),
                       self.system(off, key="already in the enrollment request")):
            result = secure_boot.check(system)
            self.assertEqual((result.state, result.notify), ("advice", False))
            self.assertNotIn("Turn it on", result.detail)
            self.assertIn("sudo rescape-setup --secure-boot", result.detail)

    def test_key_that_is_not_accepted_is_a_problem(self):
        self.assertEqual(secure_boot.check(self.system(key="not enrolled")).state, "problem")

    def test_shim_that_checks_nothing_is_not_good(self):
        state = "SecureBoot enabled\nSecureBoot validation is disabled in shim\n"
        self.assertEqual(secure_boot.check(self.system(state)).state, "advice")

    def test_unsigned_is_a_problem_and_named(self):
        for signed, name in (((0, 1, 1), self.GRUB), ((1, 0, 1), self.BOTH[1]), ((1, 1, 0), self.KERNEL)):
            with self.subTest(name=name):
                result = secure_boot.check(self.system(signed=signed))
                self.assertEqual(result.state, "problem")
                self.assertIn(name, result.detail)

    def test_shim(self):
        for shims, state in (({self.SHIM: 0, self.SPARE: 0}, "good"), ({self.SHIM: 1, self.SPARE: 0}, "advice"),
                             ({self.SHIM: 0, self.SPARE: 1}, "advice"), ({self.SHIM: 0}, "advice"),
                             ({self.SPARE: 0}, "problem")):
            with self.subTest(shims=shims):
                result = secure_boot.check(self.system(shims=shims))
                self.assertEqual(result.state, state)

    def test_spare_boot_loader_is_missing(self):
        result = secure_boot.check(self.system(signed=(1, 1), loaders=self.BOTH[:1]))
        self.assertEqual(result.state, "advice")
        self.assertIn(self.BOTH[1], result.detail)

    def test_snapshots(self):
        for snapshots in ((), (1,), (1, 1)):
            self.assertEqual(secure_boot.check(self.system(snapshots=snapshots)).state, "good")
        result = secure_boot.check(self.system(snapshots=(0, 1)))
        self.assertEqual((result.state, result.notify), ("advice", False))
        self.assertIn("kernel: 3.", result.detail)
        self.assertEqual(secure_boot.check(self.system(signed=(1, 1, 0), snapshots=(0, 1))).state, "problem")

    def test_what_cannot_be_read_is_never_good(self):
        left_out = json.dumps([{"file_name": self.GRUB, "is_signed": 1}])
        for system in (self.system("EFI variables are not supported on this system\n"), self.system(verified="null"),
                       self.system(verified=""), self.system(verified=left_out), self.system(signed=(1, 1, -1)),
                       self.system(loaders=()), self.system(snapshots=(1, -1)), self.system(key="?"),
                       self.system("SecureBoot disabled\n", verified="null"),
                       self.system(loaders=self.BOTH[1:]), self.system(shims={self.SHIM: 2}),
                       FakeSystem(files={secure_boot.KEY: ""})):
            with self.assertRaises(CheckError):
                secure_boot.check(system)


class Restart(unittest.TestCase):
    def test_modules(self):
        self.assertEqual(restart.check(FakeSystem(files={"/usr/lib/modules/6.18.1-lts": ""})).state, "good")
        self.assertEqual(restart.check(FakeSystem()).state, "advice")


PUBLIC = '<zone><service name="ssh"/><service name="dhcpv6-client"/></zone>'


class Firewall(unittest.TestCase):
    def system(self, active=0, services="ssh dhcpv6-client", ports="", default="public", others=(), enabled="enabled"):
        commands = {
            "systemctl is-active --quiet firewalld.service": (active, ""),
            "systemctl is-enabled firewalld.service": (0 if enabled == "enabled" else 1, enabled + "\n"),
            "firewall-cmd --get-default-zone": (0, default + "\n"),
            "firewall-cmd --get-active-zones": (0, f"{default}\n  interfaces: eth0\nlibvirt\n  interfaces: virbr0\n"),
            f"firewall-cmd --zone={default} --list-services": (0, services + "\n"),
            f"firewall-cmd --zone={default} --list-ports": (0, ports + "\n"),
        }
        for unit in firewall.OTHERS:
            commands[f"systemctl is-enabled --quiet {unit}"] = (0 if unit in others else 1, "")
        return FakeSystem(commands, {"/usr/lib/firewalld/zones/public.xml": PUBLIC})

    def test_usual(self):
        self.assertEqual(firewall.check(self.system()).state, "good")

    def test_off(self):
        result = firewall.check(self.system(active=3))
        self.assertEqual((result.state, result.fix), ("problem", "firewall-on"))

    def test_left_alone(self):
        for system in (self.system(active=3, others=("ufw.service",)), self.system(active=3, enabled="masked")):
            result = firewall.check(system)
            self.assertEqual((result.state, result.fix), ("advice", ""))

    def test_extra_openings_are_listed(self):
        result = firewall.check(self.system(services="ssh samba", ports="8000/tcp"))
        self.assertEqual(result.state, "advice")
        self.assertIn("8000/tcp, samba", result.detail)

    def test_trusted_zone(self):
        self.assertIn("everything", firewall.check(self.system(default="trusted")).detail)


class RemoteLogin(unittest.TestCase):
    def system(self, on, settings="passwordauthentication no\nkbdinteractiveauthentication no\n"):
        commands = {"sshd -T": (0, settings)}
        for unit in remote_login.UNITS:
            for state in ("active", "enabled"):
                commands[f"systemctl is-{state} --quiet {unit}"] = (0 if on else 1, "")
        return FakeSystem(commands)

    def test_states(self):
        self.assertEqual(remote_login.check(self.system(False)).state, "good")
        self.assertEqual(remote_login.check(self.system(True)).state, "good")
        result = remote_login.check(self.system(True, "PasswordAuthentication yes\n"))
        self.assertEqual((result.state, result.fix), ("problem", "ssh-off"))

    def test_unreadable_settings(self):
        system = self.system(True)
        system.commands["sshd -T"] = (255, "")
        with self.assertRaises(CheckError):
            remote_login.check(system)


class Accounts(unittest.TestCase):
    def system(self, shadow="ann:$y$x:1::::::\n", wheel="ann", extra=""):
        return FakeSystem(files={
            "/etc/passwd": "root:x:0:0::/root:/usr/bin/bash\nann:x:1000:1000::/home/ann:/bin/bash\n" + extra,
            "/etc/shadow": shadow,
            "/etc/group": f"wheel:x:998:{wheel}\n",
        })

    def test_good_and_no_names_in_the_answer(self):
        self.assertEqual(accounts.check(self.system()).state, "good")

    def test_empty_password(self):
        result = accounts.check(self.system(shadow="ann::1::::::\n"))
        self.assertEqual(result.state, "problem")
        self.assertNotIn("ann", result.detail)

    def test_second_root(self):
        self.assertEqual(accounts.check(self.system(extra="x:x:0:0::/:/bin/sh\n")).state, "problem")

    def test_new_administrator_stays_until_accepted(self):
        system = self.system()
        accounts.check(system)
        system.files["/etc/group"] = "wheel:x:998:ann,bob\n"
        for _ in range(2):
            self.assertEqual(accounts.check(system).fix, "accept-administrators")

    def test_returning_administrator_is_new_again(self):
        system = self.system(wheel="ann,bob")
        accounts.check(system)
        system.files["/etc/group"] = "wheel:x:998:ann\n"
        accounts.check(system)
        system.files["/etc/group"] = "wheel:x:998:ann,bob\n"
        self.assertEqual(accounts.check(system).state, "problem")


class Sources(unittest.TestCase):
    def system(self, repos="core\nextra\n", level="PackageRequired\nDatabaseOptional\n", foreign="", options="system",
               lists="/var/lib/pacman"):
        commands = {"pacman-conf --repo-list": (0, repos), "pacman-conf SigLevel": (0, level),
                    "pacman-conf DBPath": (0, "/var/lib/pacman/\n"),
                    "flatpak remotes --system --columns=name,options": (0, f"flathub\t{options}\n")}
        for name in repos.split():
            commands[f"pacman-conf --repo={name} SigLevel"] = (0, level)
        system = FakeSystem(commands, {"/usr/bin/flatpak": ""})
        if lists:
            folder = lists.format(state=system.state_dir)
            system.files.update({f"{folder}/sync/{name}.db": "" for name in repos.split()})
            commands[f"pacman -Qmq --dbpath {folder}"] = (0 if foreign else 1, foreign)
        return system

    def test_usual(self):
        self.assertEqual(sources.check(self.system()).state, "good")

    def test_new_installation_uses_the_update_checks_lists(self):
        system = self.system(foreign="yay\n", lists="{state}/checkup-db")
        self.assertIn("yay", sources.check(system).detail)

    def test_no_package_lists_is_not_good_and_accuses_nothing(self):
        self.assertEqual(sources.check(self.system(lists=None)).state, "unknown")
        result = sources.check(self.system(repos="core\nmine\n", lists=None))
        self.assertEqual(result.state, "advice")
        self.assertNotIn("outside", result.detail)

    def test_our_own_source_build_does_not_count(self):
        self.assertEqual(sources.check(self.system(foreign="rescape-linux\nrescape-guard\n")).state, "good")

    def test_relaxed_signatures(self):
        self.assertEqual(sources.check(self.system(level="PackageNever\n")).state, "problem")
        self.assertEqual(sources.check(self.system(options="system,no-gpg-verify")).state, "problem")

    def test_other_places_are_quiet_advice(self):
        result = sources.check(self.system(repos="core\nmine\n", foreign="yay\n"))
        self.assertEqual((result.state, result.notify), ("advice", False))
        self.assertIn("mine", result.detail)
        self.assertIn("yay", result.detail)


class Disk(unittest.TestCase):
    def test_states(self):
        for types, state in (("part\ncrypt\ndisk\n", "advice"), ("part\ndisk\n", "advice")):
            system = FakeSystem({"findmnt -nvo SOURCE /": (0, "/dev/x\n"), "lsblk -nso TYPE /dev/x": (0, types)})
            self.assertEqual(disk.check(system).state, "good" if "crypt" in types else state)


class ScreenLock(unittest.TestCase):
    def system(self, idle, session=0):
        return FakeSystem({"systemctl --user is-active --quiet graphical-session.target": (session, ""),
                           "systemctl --user cat rescape-idle.service": (0, ""),
                           "systemctl --user is-active --quiet rescape-idle.service": (idle, "")})

    def test_states(self):
        self.assertEqual(screen_lock.check(self.system(0)).state, "good")
        self.assertEqual(screen_lock.check(self.system(3)).state, "problem")
        self.assertIsNone(screen_lock.check(self.system(3, session=3)))


if __name__ == "__main__":
    unittest.main()
