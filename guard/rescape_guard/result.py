"""What a check says."""

from dataclasses import asdict, dataclass

GOOD = "good"
ADVICE = "advice"
PROBLEM = "problem"
UNKNOWN = "unknown"

# Worst first, as they are shown.
ORDER = (PROBLEM, ADVICE, UNKNOWN, GOOD)


@dataclass
class Result:
    id: str
    state: str
    title: str
    detail: str = ""
    # The id of a fix in fixes.py, and the words on its button.
    fix: str = ""
    fix_label: str = ""
    # False for advice that is shown but never announced.
    notify: bool = True

    def as_dict(self):
        return asdict(self)
