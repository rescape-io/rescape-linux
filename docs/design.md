# Design

**Status: approved 2026-12-23.** Values come from the current desktop (https://rescape.io/design).
Menu and login layout are decided by Whisker Menu and ReGreet. The login screen has one look, because it shows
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
- Apps draw their own window frames, so the theme styles them. An app that leaves its frame to the desktop, such as Teams,
  gets one from Wayfire's `decoration` plugin in our colours, with minimise, maximise and close. The plugin sets the
  button symbols and square corners itself. An app that says it wants no frame gets none.
- Spacing: 4, 8, 12, 16, 24.
- Easing: `cubic-bezier(0.22, 1, 0.36, 1)`. Windows open, close, minimise and
  snap over 180 ms; workspaces slide over 260 ms. `Super+Tab` shows all windows, `Super+W` all workspaces.
- Reduced motion turns every animation off (`rescape-theme motion [full|reduced|toggle|status]`, saved in `~/.local/state/rescape-linux/reduced-motion`).

## Layout

A floating glass taskbar at the bottom, 8 px from the edges: start orb, pinned apps (with Settings) and running apps, then theme switch, tray and clock. The start menu has two columns.

## Icons

`tools/icons/icons.yml` names every icon; `python3 tools/render-icons.py` writes them into `files/icons`. Apps, menu
categories, power buttons, settings windows and drives are bright tiles with a dark symbol (deep tiles with a white
symbol in light mode). File types are pages. Tray icons are flat shapes in the panel's text colour, drawn with fills
only so that GTK can recolour them. Anything not listed comes from Papirus, including the connecting and VPN states of
the network icon.

## Wallpapers, cursor and feedback

- **Wallpapers:** **Aurora** (`files/wallpapers/wallpaper-{dark,light}.jpg`, 3440×1440) by default, and `horizon`,
  `prism` and `classic`. `xfdesktop` draws them, so they are chosen in its settings window, or with
  `rescape-theme wallpaper [aurora|horizon|prism|classic|list]`. `rescape-theme` swaps our pictures between light and
  dark and leaves any other alone.
- **Lock screen:** each has a blurred `*-lock.jpg` (`gblur=sigma=28`), installed apart so that it is not offered as a
  wallpaper.
- **Cursor:** `capitaine-cursors` at size `24` (official Arch `extra` package), set consistently in `xsettings.xml`, `wayfire.ini` (`[input]`), and `rescape-session` (`XCURSOR_THEME`, `XCURSOR_SIZE`).
- **Feedback:** `bin/rescape-osd` sends synchronous `notify-send` progress toasts for volume, mute, and brightness, and saves screenshots to `~/Pictures/Screenshots/` with a preview toast.

## Where the look comes from

| File | What it styles |
|---|---|
| `files/themes/common.css` | The GTK 3 theme, on top of Orchis (focused window hairline, controls, menus) |
| `files/themes/panel.css` | Taskbar (specular glass rim, dock state indicators), Start menu, notifications. Installed as the user's `gtk.css`, the only way to override the theme's panel |
| `files/themes/gtk4-*.css` | libadwaita colours, copied into each Flatpak app's own config folder |
| `flatpak-gtk3-*.css`, made by `PKGBUILD` | `common.css` on GTK's built-in theme, copied into each Flatpak app's data folder for GTK 3 apps, which cannot see Orchis |
| `files/wayfire/wayfire.ini`, `[decoration]` | The frame for apps without their own; `rescape-theme` swaps its colours for light mode |
| `files/themes/gtklock-*.css` | Lock screen (wordmark, clock, pill password field, amber unlock button, and compact boxes for messages such as a locked account) |

A Flatpak app installed after login gets the colours at the next login or theme switch.
