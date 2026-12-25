import os
import tempfile
import unittest

import fake  # noqa: F401
from rescape_guard import scan


def report(*lines):
    found = scan.Report()
    for line in lines:
        found.add(line + "\n")
    return found


class Reports(unittest.TestCase):
    def test_found(self):
        result = report("/a/ok: OK", "/a/e: x: Eicar-Signature FOUND", scan.SUMMARY, "Scanned files: 2")
        self.assertEqual(result.found, [("/a/e: x", "Eicar-Signature")])
        self.assertIn("1 file of 2", result.words())

    def test_clean_says_only_what_was_looked_at(self):
        self.assertEqual(report("/a: OK", scan.SUMMARY).words(), "No known malware found in these files (1 checked).")

    def test_unread_files_are_counted(self):
        result = report("/a: OK", "/b: Access denied", "/c: Can't open file ERROR", scan.SUMMARY)
        self.assertIn("2 could not be read", result.words())
        self.assertEqual(report("/b: Access denied", scan.SUMMARY).words(), "None of these files could be read.")

    def test_a_scan_that_died_is_not_clean(self):
        self.assertNotIn("No known malware", report("/a: OK").words())

    def test_cancelled_is_not_clean(self):
        result = report("/a: OK")
        result.cancelled = True
        self.assertEqual(result.words(), "Stopped after checking 1 files.")

    def test_sandbox(self):
        argv = scan.command("/tmp/-x")
        self.assertIn("--unshare-net", argv)
        self.assertEqual(argv[-2:], ["--", os.path.realpath("/tmp/-x")])
        self.assertNotIn("--bind", argv)

    def test_no_signatures(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(scan.signatures_date(folder))


if __name__ == "__main__":
    unittest.main()
