"""Check the actual static index, assets and report fragments before deployment."""
from collections import Counter
from functools import lru_cache
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as ET

from figures import BASE, IMAGE


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.ids = Counter()
        self.links = set()
        self.articles = {}
        self.current = self.field = self.cover = None
        self.scripts = 0
        self.feed(file.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids[a["id"]] += 1
        if tag == "script":
            self.scripts += 1
        if tag == "meta" and a.get("property") == "og:image":
            self.cover = a["content"]
        if tag == "a" and "href" in a:
            self.links.add(a["href"])
        if tag == "article" and "id" in a:
            self.current = dict(images=[], links=set(), h3="", blockquote="", cite="")
            self.articles[a["id"]] = self.current
        if self.current:
            if tag == "img":
                require(a.get("alt", "").strip(), f'Missing alt text for {a.get("src")}')
                self.current["images"].append(a["src"])
            if tag == "a":
                self.current["links"].add(a.get("href"))
            if tag in ("h3", "blockquote"):
                self.field = tag
            if tag == "blockquote":
                self.current["cite"] = a.get("cite")

    def handle_endtag(self, tag):
        if tag == "article":
            self.current = None
        if tag == self.field:
            self.field = None

    def handle_data(self, data):
        if self.field and self.current:
            self.current[self.field] += data


@lru_cache(None)
def report_ids(path):
    return Page(path).ids


def check(root):
    out = root / "figures"
    index = Page(out / "index.html")
    manifest = json.loads((out / "manifest.json").read_text())
    require("figures/" in Page(root / "index.html").links, "Missing link from series")
    require(manifest and len(index.articles) == len(manifest), "Entry count mismatch")
    require(not index.scripts, "Figure index must work without scripts")
    pngs = set()
    for entry in manifest:
        n, k = entry["report"], entry["number"]
        key = f"fig-{n}-{k}"
        require(index.ids[key] == 1, key)
        anchor = entry.get("key", key)
        require(index.ids[anchor] == 1 and "#" + anchor in index.links, anchor)
        item = index.articles[anchor]
        caption = entry["caption"]
        require(caption.strip() and caption in item["h3"], f"Missing caption at {key}")
        require(item["blockquote"].strip(" …\n\t"), f"No quoted context at {key}")
        first = entry["views"][0]
        target = "../" + first["page"] + "#" + first["anchor"]
        require(target == item["cite"] and target in item["links"], f"Incorrect link at {key}")
        require(item["images"] == [first["stem"] + ext for ext in (".svg", ".png")],
                f"Missing image pair at {key}")
        for view in entry["views"]:
            ids = report_ids(root / view["page"])
            require(ids[view["anchor"]] == 1, f'Broken target {view["page"]}#{view["anchor"]}')
            svg, png = (out / (view["stem"] + ext) for ext in (".svg", ".png"))
            require({svg.name, png.name} <= item["links"], f"Missing downloads at {key}")
            require(ET.parse(svg).getroot().tag == "{http://www.w3.org/2000/svg}svg", svg)
            with png.open("rb") as image:
                head = image.read(24)
                image.seek(-8, 2)
                require(image.read(4) == b"IEND", f"Truncated PNG {png}")
            require(head.startswith(b"\x89PNG\r\n\x1a\n") and
                    struct.unpack(">I", head[16:20])[0] == 1200, png)
            url = BASE + "figures/" + png.name
            require(url not in pngs, f"Duplicate filename {url}")
            pngs.add(url)
    sitemap = ET.parse(root / "sitemap.xml")
    require(sitemap.findtext(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
            == BASE + "figures/", "Incorrect sitemap page")
    require(pngs == {loc.text for loc in sitemap.iter(f"{{{IMAGE}}}loc")}, "Sitemap mismatch")
    require(index.cover in pngs, "Missing og:image")
    print(f"Checked {len(manifest)} entries and {len(pngs)} image pairs")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
