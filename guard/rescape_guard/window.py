"""The Security window. It runs as the person using it; changes go through pkexec (cli.HELPERS)."""

import datetime
import shutil
import subprocess
import threading

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk  # noqa: E402

from . import art, cli, fixes, overview, userdata  # noqa: E402
from .result import ADVICE, GOOD  # noqa: E402
from .scan_page import ScanPage  # noqa: E402
from .system import System  # noqa: E402
from .widgets import box, button, label  # noqa: E402

# Asked before these, since they are easy to regret or to press by mistake.
CONFIRM = {
    "ssh-off": "Turn off remote login? Nobody will be able to log in to this computer over the network with SSH.",
    "accept-administrators": "Did you add this administrator yourself? If not, choose No and look into it.",
}
# Cards, on whatever the theme's own colours are.
STYLE = b"""
.card { border-radius: 14px; border: 1px solid alpha(@theme_fg_color, 0.10);
        background-color: alpha(@theme_fg_color, 0.035); padding: 14px; }
.card.problem { border-left: 5px solid #e5534b; }
.card.advice { border-left: 5px solid #e3a008; }
.card.unknown { border-left: 5px solid #8a949c; }
.card.good { padding: 10px 14px; }
"""
CANCELLED = (126, 127)  # pkexec: the password window was closed, or it was refused.


class Window(Gtk.ApplicationWindow):
    helpers = cli.HELPERS

    def __init__(self, app):
        super().__init__(application=app, title="Security", default_width=680, default_height=680)
        self.system = System()
        self.busy = False
        style = Gtk.CssProvider()
        style.load_from_data(STYLE)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), style,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        self.bar = Gtk.InfoBar(no_show_all=True, show_close_button=True)
        self.bar_label = label("")
        self.bar.get_content_area().add(self.bar_label)
        self.bar_label.show()
        self.undo_button = self.bar.add_button("Undo", 1)
        self.bar.connect("response", self.on_bar)

        self.tabs = Gtk.Notebook()
        self.overview = self.page("_Overview")
        self.scan_page = ScanPage(self, self.page("_Scan"))
        self.put_away = self.page("_Hidden")
        self.connect("destroy", lambda _: self.scan_page.close())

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
        self.tabs.append_page(scroll, Gtk.Label.new_with_mnemonic(title))  # Alt and the letter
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

        self.overview.add(self.hero(results, attention, checked))
        for result in attention:
            self.overview.add(self.row(result, hidden=False))
        if good:
            grid = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
            for index, result in enumerate(good):
                grid.attach(self.tile(result), index % 2, index // 2, 1, 1)
            self.overview.add(grid)
        if not put_away:
            self.put_away.add(label("Advice you hide is kept here.", dim=True))
        for result in put_away:
            self.put_away.add(self.row(result, hidden=True))
        self.overview.show_all()
        self.put_away.show_all()
        return False

    def hero(self, results, attention, checked):
        """The picture and the words for the whole computer."""
        states = [result.state for result in results] if checked else []
        loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
        loader.write(art.emblem(overview.overall(attention, checked), states).encode())
        loader.close()
        # The words beside it say the same.
        picture = Gtk.Image.new_from_pixbuf(loader.get_pixbuf())

        words = box(spacing=8)
        words.set_valign(Gtk.Align.CENTER)
        words.add(label(overview.headline(attention, checked), large=True))
        if checked:
            words.add(label(overview.tally(results)))
        words.add(label(overview.when(checked, datetime.datetime.now()), dim=True))
        actions = box(vertical=False, spacing=8)
        again = button("Check again", self.check_again)
        again.set_sensitive(not self.busy)
        actions.add(again)
        if self.busy:
            spinner = Gtk.Spinner()
            spinner.start()
            actions.add(spinner)
        words.add(actions)

        line = box(vertical=False, spacing=24)
        line.pack_start(picture, False, False, 0)
        line.pack_start(words, True, True, 0)
        return line

    def tile(self, result):
        """A check with nothing to do."""
        line = box(vertical=False, spacing=10)
        line.get_style_context().add_class("card")
        line.get_style_context().add_class(GOOD)
        icon = Gtk.Image.new_from_icon_name(overview.ICONS[GOOD], Gtk.IconSize.BUTTON)
        icon.set_valign(Gtk.Align.START)
        line.pack_start(icon, False, False, 0)
        words = box(spacing=2)
        words.add(label(result.title, bold=True))
        detail = label(result.detail, dim=True)
        detail.set_max_width_chars(28)
        words.add(detail)
        line.pack_start(words, True, True, 0)
        return line

    def row(self, result, hidden):
        line = box(vertical=False, spacing=12)
        line.get_style_context().add_class("card")
        line.get_style_context().add_class(result.state)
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

    def as_root(self, done, helper, *words, undo="", after=None):
        self.run(["pkexec", f"{self.helpers}/{helper}", *words], done, undo=undo, after=after)

    def run(self, argv, done, undo="", after=None):
        """Run a command without freezing the window."""
        self.busy = True
        self.say("Working…")
        self.reload()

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

        self.background(argv, finished)

    def background(self, argv, finished):
        """Run a command in a thread, then call finished(exit code, what it printed as errors)."""
        def work():
            try:
                ended = subprocess.run(argv, capture_output=True, text=True, errors="replace", check=False)
                code, error = ended.returncode, ended.stderr.strip()
            except OSError as failure:
                code, error = 1, str(failure)
            GLib.idle_add(lambda: finished(code, error) and False)

        threading.Thread(target=work, daemon=True).start()


def main():
    app = Gtk.Application(application_id="io.rescape.guard", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def activate(app):
        window = app.get_active_window() or Window(app)
        window.present()

    app.connect("activate", activate)
    return app.run(None)
