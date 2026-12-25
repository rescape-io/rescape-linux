"""The Security window. It runs as the person using it; changes go through pkexec (cli.HELPERS)."""

import datetime
import shutil
import subprocess
import threading

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk  # noqa: E402

from . import cli, fixes, overview, userdata  # noqa: E402
from .result import ADVICE  # noqa: E402
from .system import System  # noqa: E402

# Asked before these, since they are easy to regret or to press by mistake.
CONFIRM = {
    "ssh-off": "Turn off remote login? Nobody will be able to log in to this computer over the network with SSH.",
    "accept-administrators": "Did you add this administrator yourself? If not, choose No and look into it.",
}
CANCELLED = (126, 127)  # pkexec: the password window was closed, or it was refused.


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


class Window(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Security", default_width=620, default_height=520)
        self.system = System()
        self.busy = False

        self.bar = Gtk.InfoBar(no_show_all=True, show_close_button=True)
        self.bar_label = label("")
        self.bar.get_content_area().add(self.bar_label)
        self.bar_label.show()
        self.undo_button = self.bar.add_button("Undo", 1)
        self.bar.connect("response", self.on_bar)

        self.tabs = Gtk.Notebook()
        self.overview = self.page("Overview")
        self.put_away = self.page("Hidden")

        outer = box(spacing=0)
        outer.pack_start(self.bar, False, False, 0)
        outer.pack_start(self.tabs, True, True, 0)
        self.add(outer)

        status_file = Gio.File.new_for_path(cli.status_file(self.system))
        self.monitor = status_file.monitor_file(Gio.FileMonitorFlags.WATCH_MOVES, None)
        self.monitor.connect("changed", lambda *_: self.reload())
        self.show_all()
        self.reload()

    def page(self, title):
        content = box(spacing=12)
        content.set_border_width(18)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.add(content)
        self.tabs.append_page(scroll, Gtk.Label(label=title))
        return content

    def reload(self):
        """Ask again in the background: the session checks start programs."""
        def work():
            GLib.idle_add(self.fill, *cli.current(self.system))
        threading.Thread(target=work, daemon=True).start()

    def fill(self, results, checked):
        attention, good, put_away = overview.split(results, userdata.hidden())
        for content in (self.overview, self.put_away):
            for child in content.get_children():
                child.destroy()

        top = box(vertical=False, spacing=12)
        words = box()
        words.add(label(overview.headline(attention, checked), large=True))
        words.add(label(overview.when(checked, datetime.datetime.now()), dim=True))
        top.pack_start(words, True, True, 0)
        again = button("Check again", self.check_again)
        again.set_sensitive(not self.busy)
        top.pack_end(again, False, False, 0)
        self.overview.add(top)

        for result in attention:
            self.overview.add(self.row(result, hidden=False))
        if good:
            inside = box(spacing=12)
            inside.set_margin_top(12)
            for result in good:
                inside.add(self.row(result, hidden=False))
            folded = Gtk.Expander(label=f"Good: {', '.join(result.title for result in good)}")
            folded.get_label_widget().set_line_wrap(True)
            folded.add(inside)
            self.overview.add(folded)
        if not put_away:
            self.put_away.add(label("Advice you hide is kept here.", dim=True))
        for result in put_away:
            self.put_away.add(self.row(result, hidden=True))
        self.overview.show_all()
        self.put_away.show_all()
        return False

    def row(self, result, hidden):
        line = box(vertical=False, spacing=12)
        icon = Gtk.Image.new_from_icon_name(overview.ICONS[result.state], Gtk.IconSize.LARGE_TOOLBAR)
        icon.set_valign(Gtk.Align.START)
        line.pack_start(icon, False, False, 0)
        words = box(spacing=2)
        words.add(label(f"{overview.WORDS[result.state]}: {result.title}", bold=True))
        words.add(label(result.detail))
        line.pack_start(words, True, True, 0)
        if result.fix:
            fix = button(result.fix_label, self.fix, result)
            fix.set_sensitive(not self.busy)
            line.pack_end(fix, False, False, 0)
        if hidden:
            line.pack_end(button("Show again", self.hide, result, False), False, False, 0)
        elif result.state == ADVICE:
            line.pack_end(button("Hide", self.hide, result, True), False, False, 0)
        return line

    def hide(self, result, away):
        userdata.set_hidden(result.id, away)
        self.reload()

    def say(self, text, error=False, undo=""):
        self.bar.set_message_type(Gtk.MessageType.ERROR if error else Gtk.MessageType.INFO)
        self.bar_label.set_text(text)
        self.undo_id = undo
        self.undo_button.set_visible(bool(undo))
        self.bar.show()

    def on_bar(self, _bar, response):
        self.bar.hide()
        if response == 1 and self.undo_id:
            self.as_root("Undone.", "apply", "undo", self.undo_id)

    def confirm(self, question):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
                                   buttons=Gtk.ButtonsType.YES_NO, text=question)
        dialog.set_default_response(Gtk.ResponseType.NO)
        answer = dialog.run()
        dialog.destroy()
        return answer == Gtk.ResponseType.YES

    def fix(self, result):
        if result.fix in CONFIRM and not self.confirm(CONFIRM[result.fix]):
            return
        if result.fix in fixes.SYSTEM_FIXES:
            undo = result.fix if fixes.SYSTEM_FIXES[result.fix][1] else ""
            self.as_root("Done.", "apply", "fix", result.fix, undo=undo)
        elif result.fix == "update" and shutil.which("xfce4-terminal") and shutil.which("rescape-update"):
            subprocess.Popen(["xfce4-terminal", "-T", "Update", "-x", "rescape-update"])
        elif result.fix == "update":
            self.say("Update with: sudo pacman -Syu")
        else:
            self.run(["rescape-guard", "fix", result.fix], "Done.")

    def check_again(self):
        self.as_root("Checked.", "refresh")

    def as_root(self, done, helper, *words, undo=""):
        self.run(["pkexec", f"{cli.HELPERS}/{helper}", *words], done, undo=undo)

    def run(self, argv, done, undo="", after=None):
        """Run a command without freezing the window."""
        self.busy = True
        self.say("Working…")
        self.reload()

        def work():
            try:
                ended = subprocess.run(argv, capture_output=True, text=True, errors="replace", check=False)
                code, error = ended.returncode, ended.stderr.strip()
            except OSError as failure:
                code, error = 1, str(failure)
            GLib.idle_add(finished, code, error)

        def finished(code, error):
            self.busy = False
            if code == 0:
                self.say(done, undo=undo)
                if after:
                    after()
            elif code in CANCELLED:
                self.say("Nothing was changed.")
            else:
                self.say(error.splitlines()[-1] if error else "That did not work.", error=True)
            self.reload()
            return False

        threading.Thread(target=work, daemon=True).start()


def main():
    app = Gtk.Application(application_id="io.rescape.guard", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def activate(app):
        window = app.get_active_window() or Window(app)
        window.present()

    app.connect("activate", activate)
    return app.run(None)
