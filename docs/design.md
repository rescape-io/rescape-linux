# Design

**Status: proposal, not yet approved.** Values come from the current desktop (https://rescape.io/design).
Mockups (private): https://claude.ai/artifact/T2LVxqQdWNWrF34XVhTmkF. They are drawings, not screenshots: menu and
login layout are decided by Whisker Menu and ReGreet and may differ. The login screen has one look, because it shows
before anyone has signed in.

## Colour

| Role | Dark | Light |
|---|---|---|
| Ink / ground | `#04070a`, `#060d0e`, `#0b1618` | `#f6f9f8`, `#ffffff`, `#eaf1ef` |
| Text | `#f4f8f7`, `#c9d3d6` | `#04070a`, `#2b3a40` |
| Accent | `#3fd0ba` | `#0b7a6b` |
| One primary action per view | `#ffb547` with `#1a1204` text | the same |

## Type

Plus Jakarta Sans for the interface; JetBrains Mono for the clock, terminal and search field.

## Shape and motion

- Radius: 8 for controls, 10 for taskbar buttons, 16 for menus and cards. Windows drawn by Wayfire stay square.
- Spacing: 4, 8, 12, 16, 24.
- Easing: `cubic-bezier(0.22, 1, 0.36, 1)`. Window open and close about 180 ms, workspace slide about 250 ms.
- Reduced motion turns every animation off.

## Layout

A full-width taskbar at the bottom: start orb, pinned and running apps, then theme switch, tray, clock and a
show-desktop sliver. The start menu has two columns.
