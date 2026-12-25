"""Run the checks, and keep and show what they found."""

import datetime
import json
import os
import tempfile

from .result import ORDER, UNKNOWN, Result
from .system import CheckError

FORMAT = 1


def run_checks(system, checks):
    results = []
    for check_id, title, check in checks:
        try:
            found = check(system)
        except CheckError as error:
            found = Result(check_id, UNKNOWN, title, f"Could not check: {error}.")
        except Exception as error:  # A broken check must not hide the others.
            found = Result(check_id, UNKNOWN, title, f"Could not check ({type(error).__name__}).")
        if found is not None:  # None: the check does not apply to this computer.
            results.append(found)
    return sorted(results, key=lambda result: ORDER.index(result.state))


def document(results, now):
    checked = datetime.datetime.fromtimestamp(now).astimezone().isoformat(timespec="seconds")
    return {"format": FORMAT, "checked": checked, "results": [result.as_dict() for result in results]}


def write_json(path, data, mode=0o644):
    """Replace the file in one step, so that nothing reads half of it."""
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=folder, prefix=".new-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=1)
            file.write("\n")
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    except BaseException:
        os.unlink(temporary)
        raise


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError):
        return default
    return data if isinstance(data, type(default)) else default


def results_from(data):
    """The results in a status document, or none if it is not one we understand."""
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return []
    try:
        return [Result(**item) for item in data["results"]]
    except (KeyError, TypeError):
        return []
