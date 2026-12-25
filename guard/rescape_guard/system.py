"""Everything the checks read from the computer, in one place so that tests can stand in for it."""

import os
import subprocess
import time

STATE_DIR = "/var/lib/rescape-guard"


class CheckError(Exception):
    """The answer could not be found out. It is reported as such, never as good."""


class System:
    def __init__(self, root="/", state_dir=STATE_DIR):
        self.root = root
        self.state_dir = state_dir

    def path(self, path):
        return os.path.join(self.root, path.lstrip("/"))

    def run(self, argv, timeout=120, env=None):
        """Run a program and return (exit code, output). A program that is missing or hangs raises CheckError."""
        environment = dict(os.environ, LC_ALL="C", **(env or {}))
        try:
            done = subprocess.run(argv, capture_output=True, text=True, errors="replace", timeout=timeout,
                                  env=environment, check=False)
        except FileNotFoundError:
            raise CheckError(f"{argv[0]} is not installed") from None
        except (OSError, subprocess.TimeoutExpired) as error:
            raise CheckError(f"{argv[0]}: {error}") from None
        return done.returncode, done.stdout

    def output(self, argv, **kwargs):
        """The output of a program that has to succeed."""
        code, out = self.run(argv, **kwargs)
        if code != 0:
            raise CheckError(f"{' '.join(argv)} failed ({code})")
        return out

    def read(self, path):
        try:
            with open(self.path(path), encoding="utf-8", errors="replace") as file:
                return file.read()
        except OSError as error:
            raise CheckError(f"cannot read {path}: {error.strerror}") from None

    def exists(self, path):
        return os.path.exists(self.path(path))

    def now(self):
        return time.time()

    def kernel(self):
        return os.uname().release
