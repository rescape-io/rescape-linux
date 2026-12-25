"""The Scan tab of the Security window."""

import os
import threading

from gi.repository import Gio, GLib, Gtk

from . import scan
from .widgets import box, button, label

INSTALL_QUESTION = ("Install ClamAV, a free virus scanner? It needs about 180 MB, plus its signatures. "
                    "It runs only when you scan.")


class ScanPage:
    def __init__(self, window, content):
        self.window = window
        self.content = content
        self.current = None
        self.volumes = Gio.VolumeMonitor.get()
        self.volumes.connect("mount-added", lambda *_: self.build())
        self.volumes.connect("mount-removed", lambda *_: self.build())
        self.build()

    def build(self):
        if self.current:  # Do not rebuild under a running scan.
            return
        for child in self.content.get_children():
            child.destroy()
        self.content.add(label("Check files for known malware", large=True))
        if not scan.installed():
            self.content.add(label("A virus scanner is not installed. Apps from the usual places rarely need one; "
                                   "it helps with files and USB sticks you got from others."))
            self.content.add(button("Install scanner…", self.install))
            self.content.show_all()
            return

        date = scan.signatures_date()
        self.content.add(label(f"Signatures from {date:%-d %B %Y}. They are updated before each scan." if date
                               else "Signatures are downloaded before the first scan.", dim=True))
        self.choices = box(vertical=False, spacing=8)
        downloads = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
        if downloads and os.path.isdir(downloads):
            self.choices.add(button("Scan Downloads", self.start, downloads))
        self.choices.add(button("Scan a folder…", self.choose))
        for mount in self.volumes.get_mounts():
            path = mount.get_root().get_path()
            if path and mount.get_drive() and mount.get_drive().is_removable():
                self.choices.add(button(f"Scan {mount.get_name()}", self.start, path))
        self.content.add(self.choices)

        self.progress = Gtk.ProgressBar(no_show_all=True, show_text=True)
        self.content.add(self.progress)
        self.cancel = button("Cancel", self.stop)
        self.cancel.set_no_show_all(True)
        self.cancel.set_halign(Gtk.Align.START)
        self.content.add(self.cancel)
        self.outcome = box(spacing=8)
        self.content.add(self.outcome)
        self.content.show_all()

    def install(self):
        if self.window.confirm(INSTALL_QUESTION):
            self.window.as_root("The scanner is installed.", "apply", "fix", "install-scanner", after=self.build)

    def choose(self):
        dialog = Gtk.FileChooserNative.new("Choose a folder to scan", self.window,
                                           Gtk.FileChooserAction.SELECT_FOLDER, "Scan", "Cancel")
        path = dialog.get_filename() if dialog.run() == Gtk.ResponseType.ACCEPT else None
        dialog.destroy()
        if path:
            self.start(path)

    def start(self, path):
        """Update the signatures, then scan."""
        def updated(code):
            date = scan.signatures_date()
            if code == 0:
                self.scan(path)
            elif date and self.window.confirm(f"The signatures could not be updated. Scan with the ones from "
                                              f"{date:%-d %B %Y}?"):
                self.scan(path)
            else:
                self.finish("Nothing was scanned: the signatures could not be updated.")

        self.current = True
        self.choices.set_sensitive(False)
        for child in self.outcome.get_children():
            child.destroy()
        self.show_progress("Updating the signatures…")
        self.window.background(["pkexec", f"{self.window.helpers}/signatures"], lambda code, _: updated(code))

    def show_progress(self, text):
        self.progress.set_text(text)
        self.progress.show()
        self.progress.pulse()

    def scan(self, path):
        running = self.current = scan.Scan(path)
        self.show_progress("Starting. This takes a little while…")
        self.cancel.show()
        timer = GLib.timeout_add(200, lambda: self.tick(running))

        def work():
            try:
                running.run()
            except OSError:
                pass  # The report says that it did not finish.
            GLib.idle_add(done)

        def done():
            GLib.source_remove(timer)
            self.finish(running.report.words(), running.report.found)
            return False

        threading.Thread(target=work, daemon=True).start()

    def tick(self, running):
        files = running.report.files
        self.show_progress(f"{files} files checked" if files else "Starting. This takes a little while…")
        return True

    def stop(self):
        if isinstance(self.current, scan.Scan):
            self.current.cancel()

    def finish(self, words, found=()):
        self.current = None
        self.progress.hide()
        self.cancel.hide()
        self.choices.set_sensitive(True)
        self.outcome.add(label(words, bold=True))
        for path, name in found:
            row = box(vertical=False, spacing=12)
            row.pack_start(label(f"{path}\n{name}"), True, True, 0)
            row.pack_end(button("Move to Trash", self.trash, path, row), False, False, 0)
            self.outcome.add(row)
        if found:
            self.outcome.add(label("A scanner can be wrong. Keep a file you know and trust.", dim=True))
        self.outcome.add(label("Very large files are only partly checked.", dim=True))
        self.outcome.show_all()

    def trash(self, path, row):
        try:
            Gio.File.new_for_path(path).trash(None)
        except GLib.Error as error:
            self.window.say(f"Could not move it to the Trash: {error.message}", error=True)
        else:
            row.destroy()

    def close(self):
        self.stop()
