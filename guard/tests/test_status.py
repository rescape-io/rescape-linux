import json
import os
import stat
import unittest

from fake import NOW, FakeSystem
from rescape_guard import cli, status
from rescape_guard.result import Result
from rescape_guard.system import CheckError


def failing(system):
    raise CheckError("sshd is not installed")


def broken(system):
    raise KeyError("x")


CHECKS = (("a", "A", lambda system: Result("a", "good", "A")),
          ("b", "B", failing), ("c", "C", broken),
          ("d", "D", lambda system: None),
          ("e", "E", lambda system: Result("e", "problem", "E")))


class Status(unittest.TestCase):
    def test_a_failed_check_is_never_good_and_problems_come_first(self):
        results = status.run_checks(FakeSystem(), CHECKS)
        self.assertEqual([(r.id, r.state) for r in results],
                         [("e", "problem"), ("b", "unknown"), ("c", "unknown"), ("a", "good")])

    def test_written_whole_and_readable_by_all(self):
        system = FakeSystem()
        path = cli.status_file(system)
        status.write_json(path, status.document(status.run_checks(system, CHECKS), NOW))
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o644)
        with open(path, encoding="utf-8") as file:
            self.assertEqual(len(status.results_from(json.load(file))), 4)
        self.assertEqual(os.listdir(system.state_dir), ["status.json"])

    def test_nonsense_is_not_a_result(self):
        for data in ({}, {"format": 99, "results": []}, {"format": 1, "results": [{"nonsense": 1}]}, []):
            self.assertEqual(status.results_from(data), [])


if __name__ == "__main__":
    unittest.main()
