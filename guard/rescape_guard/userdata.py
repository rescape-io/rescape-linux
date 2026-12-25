"""What belongs to the person at the keyboard: hidden advice, and what has been announced."""

import os

from .status import read_json, write_json


def config_path(name):
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "rescape-guard", name)


def state_path(name):
    base = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    return os.path.join(base, "rescape-guard", name)


def hidden():
    return set(read_json(config_path("hidden.json"), []))


def set_hidden(check_id, hide):
    ids = hidden()
    ids.add(check_id) if hide else ids.discard(check_id)
    write_json(config_path("hidden.json"), sorted(ids), mode=0o600)
