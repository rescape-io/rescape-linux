#!/usr/bin/env python3
"""Render the Rescape icon themes into files/icons. The output is committed; run this only after a change.

The plain folder, home, Start button and theme toggle icons are drawn by hand and not touched here.
"""

import pathlib
import shutil

import jinja2
import yaml

TOOLS = pathlib.Path(__file__).resolve().parent
ICONS = TOOLS.parent / "files" / "icons"


def main():
    config = yaml.safe_load((TOOLS / "icons" / "icons.yml").read_text())
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(TOOLS / "icons"), trim_blocks=True, keep_trailing_newline=True
    )
    for theme, palette in config["palette"].items():
        for kind, template, subdir in (
            ("folders", "folder", "places"),
            ("apps", "app", "apps"),
            ("files", "file", "mimetypes"),
            ("status", "status", "status"),
        ):
            out = ICONS / f"Rescape-{theme}" / "scalable" / subdir
            out.mkdir(parents=True, exist_ok=True)
            for entry in config[kind]:
                glyph = (TOOLS / "icons" / "glyphs" / kind / f"{entry['glyph']}.svg").read_text().rstrip()
                svg = env.get_template(f"{template}.svg.j2").render(palette=palette, glyph=glyph)
                for name in entry["names"]:
                    (out / f"{name}.svg").write_text(svg)


if __name__ == "__main__":
    main()
