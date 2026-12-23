# Design

**Status: approved 2026-12-23.** Values come from the current desktop (https://rescape.io/design).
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

Plus Jakarta Sans for reading; JetBrains Mono for the clock, terminal and the primary button.

## Shape and motion

- Buttons and fields are pills; 16 for menus and cards, 14 for windows, 24 for the floating taskbar. Hairline borders.
- Apps draw their own window frames, so the theme styles them. An app that cannot do that gets no frame.
- Spacing: 4, 8, 12, 16, 24.
- Easing: `cubic-bezier(0.22, 1, 0.36, 1)`. Windows zoom in over 220 ms, minimise over 280 ms,
  snap over 250 ms; workspaces slide over 260 ms. `Super+Tab` shows all windows, `Super+W` all workspaces.
- Reduced motion turns every animation off.

## Layout

A floating glass taskbar at the bottom, 8 px from the edges: start orb, pinned and running apps, then theme switch, tray and clock. The start menu has two columns.

## Where the look comes from

| File | What it styles |
|---|---|
| `files/themes/common.css` | The GTK 3 theme, on top of Orchis |
| `files/themes/panel.css` | Taskbar, Start menu, notifications. Installed as the user's `gtk.css`, the only way to override the theme's panel |
| `files/themes/gtk4-*.css` | libadwaita colours, copied into each Flatpak app's own config folder |

A Flatpak app installed after login gets the colours at the next login or theme switch.
