import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rescape_guard.system import CheckError, System  # noqa: E402

NOW = 1_800_000_000


class FakeSystem(System):
    """Answers from tables: commands maps a command line to (code, output), files maps a path to its text. Anything
    else is missing, as on a computer that does not have it."""

    def __init__(self, commands=None, files=None, kernel="6.18.1-lts"):
        super().__init__(state_dir=tempfile.mkdtemp())
        self.commands = commands or {}
        self.files = files or {}
        self._kernel = kernel
        self.ran = []

    def run(self, argv, timeout=120, env=None):
        line = " ".join(argv)
        self.ran.append(line)
        if line not in self.commands:
            raise CheckError(f"{argv[0]} is not installed")
        return self.commands[line]

    def read(self, path):
        if path not in self.files:
            raise CheckError(f"cannot read {path}: missing")
        return self.files[path]

    def exists(self, path):
        return path in self.files

    def now(self):
        return NOW

    def kernel(self):
        return self._kernel
