"""The few widgets the window is made of."""

from gi.repository import GLib, Gtk


def label(text, *, bold=False, dim=False, large=False):
    widget = Gtk.Label(label=text, xalign=0, wrap=True, max_width_chars=60)
    if bold or large:
        size = ' size="x-large"' if large else ""
        widget.set_markup(f'<span weight="bold"{size}>{GLib.markup_escape_text(text)}</span>')
    if dim:
        widget.get_style_context().add_class("dim-label")
    return widget


def button(text, action, *args):
    widget = Gtk.Button(label=text, valign=Gtk.Align.CENTER)
    widget.connect("clicked", lambda _: action(*args))
    return widget


def box(vertical=True, spacing=6):
    return Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL, spacing=spacing)
