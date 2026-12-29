"""Run after rendering. Exercise the export in a disposable homepage tree."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from check_figures import Page, require
from export_overview import export, URL
from figures import BASE, IMAGE
from key_figures import select


def test(site):
    source = site / "figures"
    entries = json.loads((source / "manifest.json").read_text())
    selected = select(entries)
    pictures = [pic for section in selected for pic in section["pictures"]]
    keys = {pic["id"] for pic in pictures}
    require(len(selected) == 6 and len(keys) == 8, "Unexpected overview inventory")
    # Exercise selection after both the order and the assigned numbers change.
    changed = deepcopy(entries[::-1])
    for entry in changed:
        entry.pop("key", None)
        entry["number"] += 1
    require(select(changed) == selected, "Selection depends on a figure number")
    duplicate = next(e for e in entries if e.get("key"))
    try:
        select(entries + [duplicate])
    except ValueError:
        pass
    else:
        raise ValueError("Ambiguous choice accepted")
    index = Page(source / "index.html")
    with TemporaryDirectory() as tmp:
        home = Path(tmp)
        export(site, home)
        output = home / "overview"
        page = Page(output / "index.html")
        sitemap = ET.parse(home / "sitemap.xml")
        urls = {loc.text for loc in sitemap.iter(f"{{{IMAGE}}}loc")}
        require(urls == {URL + key + ".png" for key in keys}, "Wrong overview sitemap")
        require(page.cover in urls, "No overview cover")
        for key in keys:
            require(index.ids[key] == 1, key)
            require(BASE + "figures/#" + key in page.links, key)
            for ext in (".svg", ".png"):
                name = key + ext
                require((output / name).is_file() and name in page.links, name)
    print("Checked stable anchors and overview export")


if __name__ == "__main__":
    test(Path(sys.argv[1]))
