"""Say once when something got worse."""

import shutil
import subprocess

from . import userdata
from .result import ADVICE, GOOD, PROBLEM
from .status import read_json, write_json

SEVERITY = {ADVICE: 1, PROBLEM: 2}


def news(results, hidden, told):
    """The results to announce, and what has then been announced: {check id: severity}."""
    fresh, now = [], dict(told)
    for result in results:
        if result.state == GOOD:
            now.pop(result.id, None)
        severity = SEVERITY.get(result.state, 0)
        if not severity or not result.notify or result.id in hidden:
            continue
        if severity > now.get(result.id, 0):
            fresh.append(result)
        now[result.id] = severity
    return fresh, now


def message(fresh):
    if len(fresh) == 1:
        return fresh[0].title, fresh[0].detail
    return f"{len(fresh)} security things need attention", "\n".join(result.title for result in fresh)


def run(results):
    path = userdata.state_path("announced.json")
    fresh, told = news(results, userdata.hidden(), read_json(path, {}))
    if not fresh:
        write_json(path, told, mode=0o600)
        return 0
    if not shutil.which("notify-send"):
        return 1
    title, body = message(fresh)
    # With an action, notify-send waits until the message is clicked or closed, and prints what was chosen.
    sender = subprocess.Popen(["notify-send", "--app-name=Security", "--icon=security-medium", "--action=default=Open",
                               "--action=open=Open", title, body], stdout=subprocess.PIPE, text=True)
    try:
        sender.wait(timeout=2)
    except subprocess.TimeoutExpired:
        pass
    if sender.poll() not in (None, 0):
        return 1  # No notification service yet: say it next time.
    write_json(path, told, mode=0o600)
    chosen = sender.communicate()[0].strip()
    if chosen in ("default", "open"):
        subprocess.Popen(["rescape-guard-window"], start_new_session=True)
    return 0
