"""The words the window shows, kept apart from GTK so that they can be tested."""

import datetime

from .result import ADVICE, GOOD, PROBLEM, UNKNOWN

ICONS = {PROBLEM: "dialog-error", ADVICE: "dialog-warning", UNKNOWN: "dialog-question-symbolic", GOOD: "emblem-ok-symbolic"}
WORDS = {PROBLEM: "Problem", ADVICE: "Advice", UNKNOWN: "Not checked", GOOD: "Good"}


def split(results, hidden):
    """(to show open, good, hidden by the person)."""
    attention, good, put_away = [], [], []
    for result in results:
        if result.state == GOOD:
            good.append(result)
        elif result.id in hidden and result.state != PROBLEM:
            put_away.append(result)
        else:
            attention.append(result)
    return attention, good, put_away


def headline(attention, checked):
    """Never claims that the computer is safe: only what was looked at."""
    if not checked:
        return "Not checked yet"
    wrong = sum(result.state != UNKNOWN for result in attention)
    if wrong:
        return f"{wrong} {'thing needs' if wrong == 1 else 'things need'} attention"
    if attention:
        return "Some things could not be checked"
    return "No problems found"


def when(checked, now):
    if not checked:
        return "Press Check again to look now."
    then = datetime.datetime.fromisoformat(checked)
    days = (now.astimezone(then.tzinfo).date() - then.date()).days
    day = "today" if days == 0 else "yesterday" if days == 1 else f"on {then.day} {then:%B}"
    return f"Checked {day} at {then:%H:%M}"


def overall(attention, checked):
    """The state of the picture: the worst of what is shown."""
    states = {result.state for result in attention}
    if PROBLEM in states:
        return PROBLEM
    if ADVICE in states:
        return ADVICE
    return UNKNOWN if states or not checked else GOOD


def tally(results):
    good = sum(result.state == GOOD for result in results)
    return f"{good} of {len(results)} checks are good" if results else ""
