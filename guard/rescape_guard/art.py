"""The Overview's picture, as SVG: a shield inside a ring with one piece for each check. Kept apart from GTK so that it
can be tested."""

import math

from .result import ADVICE, GOOD, PROBLEM, UNKNOWN

# Light and dark ends of each state's colour; they read on both themes.
COLOURS = {GOOD: ("#5fe0cb", "#1f9a87"), ADVICE: ("#ffd36b", "#d99100"), PROBLEM: ("#ff7b72", "#d13c3c"),
           UNKNOWN: ("#b4bcc2", "#77828a")}
# What is drawn inside the shield, so that the state does not rest on colour.
MARKS = {
    GOOD: '<path d="M71 102l20 20 38-42" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" '
          'stroke-linejoin="round"/>',
    ADVICE: '<path d="M100 70v36" stroke="#fff" stroke-width="14" stroke-linecap="round"/>'
            '<circle cx="100" cy="130" r="8.5" fill="#fff"/>',
    PROBLEM: '<path d="M78 80l44 44M122 80l-44 44" stroke="#fff" stroke-width="14" stroke-linecap="round"/>',
    UNKNOWN: '<path d="M83 83a17 17 0 1134 0c0 14-17 13-17 28" fill="none" stroke="#fff" stroke-width="12" '
             'stroke-linecap="round"/><circle cx="100" cy="132" r="8" fill="#fff"/>',
}
SHIELD = "M100 40l48 17v37c0 34-20 55-48 68-28-13-48-34-48-68V57z"
RADIUS = 88


def point(angle):
    """A point on the ring; 0 degrees is the top, clockwise."""
    radians = math.radians(angle - 90)
    return f"{100 + RADIUS * math.cos(radians):.2f} {100 + RADIUS * math.sin(radians):.2f}"


def ring(states):
    if not states:
        return f'<circle cx="100" cy="100" r="{RADIUS}" fill="none" stroke="#88929a" stroke-opacity="0.35" ' \
               'stroke-width="9"/>'
    step = 360 / len(states)
    gap = 11 if len(states) > 1 else 0.1  # A single arc cannot close on itself.
    pieces = []
    for index, state in enumerate(states):
        start, end = index * step + gap / 2, (index + 1) * step - gap / 2
        large = 1 if end - start > 180 else 0
        pieces.append(f'<path d="M{point(start)}A{RADIUS} {RADIUS} 0 {large} 1 {point(end)}" fill="none" '
                      f'stroke="{COLOURS[state][1]}" stroke-width="9" stroke-linecap="round"/>')
    return "".join(pieces)


def emblem(overall, states, size=168):
    """The picture for the whole computer's state, and each check's state for the ring."""
    top, bottom = COLOURS[overall]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="{size}" height="{size}">'
            '<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
            '<radialGradient id="g"><stop offset="0.45" stop-color="'
            f'{top}" stop-opacity="0.35"/><stop offset="1" stop-color="{top}" stop-opacity="0"/></radialGradient></defs>'
            '<circle cx="100" cy="100" r="82" fill="url(#g)"/>'
            f'{ring(states)}<path d="{SHIELD}" fill="url(#s)"/>{MARKS[overall]}</svg>')
