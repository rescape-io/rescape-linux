"""The optional malware scan with ClamAV. It only reports: nothing is changed or removed."""

import datetime
import glob
import os
import shutil
import subprocess

DATABASE = "/var/lib/clamav"
SUMMARY = "----------- SCAN SUMMARY -----------"
UNREADABLE = ("Access denied", " ERROR")


def installed():
    return shutil.which("clamscan") is not None


def signatures_date(folder=DATABASE):
    """When the newest signatures arrived, or None without any."""
    files = glob.glob(f"{folder}/*.c[vl]d")
    if not files:
        return None
    return datetime.date.fromtimestamp(max(os.path.getmtime(path) for path in files))


def command(target):
    """clamscan in a sandbox that can read but not write, with no network: it parses files nobody trusts."""
    target = os.path.realpath(target)
    return ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
            # Again, in case the folder is under /tmp.
            "--ro-bind", target, target,
            "--unshare-net", "--unshare-pid", "--die-with-parent", "--new-session",
            "clamscan", "--recursive", "--stdout", "--follow-dir-symlinks=0", "--follow-file-symlinks=0",
            "--", target]


class Report:
    def __init__(self):
        self.files = 0  # Read and checked so far.
        self.found = []  # (path, name of the malware)
        self.unreadable = 0
        self.finished = False  # clamscan reached its summary.
        self.cancelled = False

    def add(self, line):
        line = line.rstrip("\n")
        if line == SUMMARY:
            self.finished = True
        if self.finished:
            return
        if line.endswith(" FOUND") and ": " in line:
            path, _, name = line[:-len(" FOUND")].rpartition(": ")
            self.found.append((path, name))
            self.files += 1
        elif line.endswith(": OK") or line.endswith(": Empty file"):
            self.files += 1
        elif any(mark in line for mark in UNREADABLE) or ": Can't " in line:
            self.unreadable += 1

    def words(self):
        if self.cancelled:
            text = f"Stopped after checking {self.files} files."
        elif not self.finished:
            return "The scan did not finish. Nothing can be said about these files."
        elif not self.files and self.unreadable:
            return "None of these files could be read."
        elif self.found:
            count = len(self.found)
            text = f"Known malware found in {count} {'file' if count == 1 else 'files'} of {self.files} checked."
        else:
            text = f"No known malware found in these files ({self.files} checked)."
        if self.cancelled and self.found:
            text += f" Known malware was found in {len(self.found)} of them."
        if self.unreadable:
            text += f" {self.unreadable} could not be read."
        return text


class Scan:
    """One scan. run() blocks, so call it from a thread; cancel() may come from another."""

    def __init__(self, target):
        self.target = target
        self.report = Report()
        self.process = None

    def run(self, progress=lambda report: None):
        if not self.report.cancelled:
            self.process = subprocess.Popen(command(self.target), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                            text=True, errors="replace")
            # Cancel may have come while it was starting.
            if self.report.cancelled:
                self.process.terminate()
            for line in self.process.stdout:
                self.report.add(line)
                progress(self.report)
            self.process.wait()
        return self.report

    def cancel(self):
        self.report.cancelled = True
        if self.process:
            self.process.terminate()
