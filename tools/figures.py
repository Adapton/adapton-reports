"""Index SVG figures on numbered reports and their companion pages."""
from collections import defaultdict
import struct
from html import escape, unescape
from html.parser import HTMLParser
from key_figures import highlights, select
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET

BASE = "https://adapton.github.io/adapton-reports/"
IMAGE = "http://www.google.com/schemas/sitemap-image/1.1"


def text(markup):
    return " ".join(unescape(re.sub(r"<[^>]*>", "", markup)).split())


def prose(markup):
    # Preserve inline code without carrying links, attributes or scripts across.
    parts = re.split(r"(<code\b[^>]*>.*?</code>)", markup, flags=re.S)
    return "".join(f"<code>{escape(text(s))}</code>" if i % 2 else
                   escape(unescape(re.sub(r"<[^>]*>", "", s)))
                   for i, s in enumerate(parts)).strip()


def excerpt(paragraphs, before):
    """Walk out from the figure. Keep the nearest sentences on each side."""
    result, count = [], 0
    for paragraph in reversed(paragraphs) if before else paragraphs:
        if count >= 120:
            break
        sentences = re.split(r'(?<=[.!?])\s+(?![^<]*</code>)', paragraph)
        kept = []
        for sentence in reversed(sentences) if before else sentences:
            size = len(text(sentence).split())
            if count + size > 200:
                kept.append("…")
                count = 200
                break
            kept.append(sentence)
            count += size
        result.append(" ".join(reversed(kept) if before else kept))
    return "".join(f"<p>{s}</p>" for s in (reversed(result) if before else result) if s)


# Chart hosts whose scripts create their entire SVG subtree after load.
# Use a stable, published container as the in-context target.
HOSTS = {
    "004/index.html": {"curve": ["Cumulative milliseconds through sixteen renames"]},
    "005/index.html": {"plot": ["27 paired repair times"]},
    "006/index.html": {"plot": ["27 paired repair times"]},
    "007/index.html": {"profile": ["Elapsed time per edit"]},
    "023/index.html": {"replay": ["Reversal dependency graph"]},
    "024/index.html": {"points": ["Quadtree dependency graph"]},
    "030/original.html": {"plots": ["Rust crossover", "OCaml crossover"]},
    "034/index.html": {"reversal": ["Adapton guard first", "Incremental two binds", "Incremental one selector"]},
    "035/index.html": {
        "pivot": ["Adapton named sites", "Incremental independent", "Incremental staged"],
        "scopeLab": ["Adapton named sites", "Incremental whole snapshot", "Incremental patch"],
        "logicLab": ["Adapton demand", "Incremental Select", "Incremental Keep"],
    },
}


class Report(HTMLParser):
    """Track source offsets so only missing IDs change in the published HTML."""
    def __init__(self, source, page):
        super().__init__()
        self.source = source
        self.hosts = HOSTS.get(page, {})
        self.lines = [0] + [m.end() for m in re.finditer("\n", source)]
        self.plots, self.paragraphs, self.sections = [], [], {}
        self.blocks, self.figure = {}, None
        self.svg = None
        self.skip = 0
        self.feed(source)
        self.close()

    def position(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("template", "script", "style", "nav", "pre"):
            self.skip += 1
        if self.skip or self.svg is not None:
            return
        pos = self.position()
        for index, label in enumerate(self.hosts.get(a.get("id"), [])):
            self.plots.append(dict(pos=pos, attrs=dict(id=a["id"], alt=label),
                                   figure=self.figure, at=len(self.paragraphs),
                                   path=list(self.sections.values()), child=index))
        if tag == "figure":
            self.figure = {}
        if tag in ("p", "figcaption", "h1", "h2", "h3", "h4", "h5", "h6"):
            self.blocks[tag] = pos + len(self.get_starttag_text())
        if tag == "svg" or (tag == "img" and a.get("src", "").endswith(".svg")):
            item = dict(pos=pos, attrs=a, figure=self.figure, at=len(self.paragraphs),
                        path=list(self.sections.values()))
            if tag == "svg":
                self.svg = item
            else:
                self.plots.append(item)

    def handle_endtag(self, tag):
        if tag in ("template", "script", "style", "nav", "pre"):
            self.skip -= 1
            return
        if self.skip:
            return
        if self.svg is not None:
            if tag == "svg":
                item, self.svg = self.svg, None
                raw = self.source[item["pos"]:self.position()] + "</svg>"
                a = item["attrs"]
                # Shared paint definitions and small legend swatches are not plots.
                if a.get("width") == "0" or (a.get("width") == "74" and
                                             a.get("aria-hidden") == "true"):
                    return
                item["raw"] = raw
                self.plots.append(item)
            return
        if tag == "figure":
            self.figure = None
        if tag not in self.blocks:
            return
        raw = self.source[self.blocks.pop(tag):self.position()]
        if tag == "p":
            if self.figure is None and text(raw):
                self.paragraphs.append(prose(raw))
        elif tag == "figcaption":
            if self.figure is not None:
                self.figure["caption"] = text(raw)
        else:
            level = int(tag[1])
            self.sections = {k: v for k, v in self.sections.items() if k < level}
            self.sections[level] = text(raw.split('<span class="section-links"')[0])


def variant(page, attrs, raw):
    """Return a plot family and a descriptive view name, or an ungrouped plot."""
    model = attrs.get("data-model", "")
    match = re.fullmatch(r"cost-item-(\d+)-(.+)", model)
    if match:
        size, edit = match.groups()
        return edit, f"{int(size):,} definitions"
    match = re.fullmatch(r"(cost-.+)-(digits|type|mixed)", model)
    if match:
        return match.groups()
    if page.name == "comparisons.html":
        name, _, label = attrs.get("aria-label", "").partition(" · ")
        if label:
            view = "without Fresh" if "detail without Fresh" in raw else "all engines"
            return name, f"{label} · {view}"
    return None, ""


def collect(root, series):
    out = root / "figures"
    out.mkdir(exist_ok=True)
    entries = []
    for report in sorted(series, key=lambda r: -r["n"]):
        n = f'{report["n"]:03}'
        folder = root / n
        number = 0
        for page in sorted(folder.glob("*.html"), key=lambda p: (p.name != "index.html", p.name)):
            if n == "040" and page.name == "article.html":
                # The source fragment is embedded in the finished article.
                continue
            source = page.read_text()
            if "<svg" not in source and ".svg" not in source:
                continue
            doc = Report(source, page.relative_to(root).as_posix())
            groups, inserts = {}, []
            for i, plot in enumerate(doc.plots, 1):
                a, raw = plot["attrs"], plot.get("raw", "")
                family, label = variant(page, a, raw)
                anchor = a.get("id")
                # The adapter switch replaces this SVG on load. Anchor its article.
                if n == "034" and not anchor and plot["path"][-1:] == ["Jane Street Incremental"]:
                    anchor = f"report-figure-{i}"
                    offset = source.rindex("<article", 0, plot["pos"]) + len("<article")
                    inserts.append((offset, f' id="{anchor}"'))
                    plot["child"] = 0
                if not anchor:
                    anchor = f"report-figure-{i}"
                    inserts.append((plot["pos"] + 4, f' id="{anchor}"'))
                path = plot["path"]
                if path and path[0] == report["title"]:
                    path = path[1:]
                if path and path[0].startswith(f"Report {n} · "):
                    path = path[1:]
                title = re.search(r"<title\b[^>]*>(.*?)</title>", raw, re.S)
                alt = a.get("alt") or a.get("aria-label") or (text(title[1]) if title else "")
                caption = (plot["figure"] or {}).get("caption") or alt or (path or [report["title"]])[-1]
                if not alt and len(path) > 1 and not (plot["figure"] or {}).get("caption"):
                    caption = " · ".join(path[-2:])
                if not family or family not in groups:
                    number += 1
                    at = plot["at"]
                    entry = dict(report=n, title=report["title"], number=number,
                                 caption=caption, path=path, views=[],
                                 before=excerpt(doc.paragraphs[:at], True),
                                 after=excerpt(doc.paragraphs[at:], False))
                    # The report counts raster plots too. Preserve the SVG asset
                    # numbers and permalinks, but show the report's own label.
                    if re.match(rf"^Figure {int(n)}[.]\d+ · ", caption):
                        entry["label"], entry["caption"] = caption.split(" · ", 1)
                    entries.append(entry)
                    if family:
                        groups[family] = entry
                else:
                    entry = groups[family]
                description = alt or caption
                if family and path and page.name == "technical.html":
                    description = f"{path[-1]} — {description}"
                slug = re.sub("[^a-z0-9]+", "-", description.lower())[:68].strip("-")
                stem = f'{n}-{entry["number"]}-{slug or "figure"}'
                if entry["views"]:
                    stem += f'-view-{len(entry["views"])+1}'
                view = dict(page=page.relative_to(root).as_posix(), anchor=anchor,
                            label=label, stem=stem, alt=description, src=a.get("src", ""))
                if "child" in plot:
                    view["child"] = plot["child"]
                entry["views"].append(view)
                if raw and a.get("data-model", "").startswith("cost-item-") and "<template>" in source[plot["pos"]+len(raw):][:15]:
                    entry["views"].append(dict(view, stem=stem+"-detail", detail=True,
                                               label=label+" · without Fresh"))
                if raw:
                    if "xmlns=" not in raw.split(">")[0]:
                        raw = raw.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
                    (out / (stem + ".svg")).write_text(raw)
            for offset, change in reversed(inserts):
                source = source[:offset] + change + source[offset:]
            if inserts:
                page.write_text(source)
    return entries


def article(entry, out):
    n, k = entry["report"], entry["number"]
    main, *variants = entry["views"]
    stem = main["stem"]
    url = escape("../" + main["page"] + "#" + main["anchor"])
    path = " › ".join([f"Report {n}", *entry["path"]])
    # Reserve space before lazy loading, so a deep link stays put as images load.
    dimensions = ""
    png = out / (stem + ".png")
    if png.exists():
        with png.open("rb") as file:
            width, height = struct.unpack(">II", file.read(24)[16:])
        dimensions = f'width="{width}" height="{height}" '
    pictures = "".join(
        f'<a href="{stem}.{ext}"><span>{label}</span>'
        f'<img {dimensions}loading="lazy" decoding="async" src="{stem}.{ext}" '
        f'alt="{escape(main["alt"])} ({ext.upper()})"></a>'
        for ext, label in [("svg", "SVG · vector"), ("png", "PNG · 1,200 px")])
    links = "".join(
        f'<li>{escape(v["label"])} <a href="{v["stem"]}.svg">SVG</a> '
        f'<a href="{v["stem"]}.png">PNG</a></li>' for v in variants)
    if links:
        links = (f'<details><summary>{len(variants)} other view'
                 f'{"s" if len(variants) != 1 else ""}</summary><ul>{links}</ul></details>')
    quote = entry["before"]
    if quote and entry["after"]:
        quote += '<hr aria-label="Figure appears here">'
    quote += entry["after"]
    if not quote:
        quote = "<p>This figure stands alone on a page without surrounding paragraphs.</p>"
    anchor = entry.get("key", f"fig-{n}-{k}")
    alias = f' id="fig-{n}-{k}"' if "key" in entry else ""
    title = entry.get("label", f"Figure {int(n)}.{k}")
    return f"""<article id="{anchor}">
<h3{alias}><a href="#{anchor}">{escape(title)}</a> {escape(entry['caption'])}</h3>
<p class="path">{escape(path)}</p>
<div class="pair">{pictures}</div>
<div class="source">From Report {n}</div>
<blockquote cite="{url}">{quote}</blockquote>
<footer><a href="{url}">In context ↗</a> <a href="{stem}.svg">SVG</a>
<a href="{stem}.png">PNG</a> <a href="#top">Back to reports ↑</a></footer>
{links}</article>"""


def write_index(root, entries):
    out = root / "figures"
    sections = select(entries)
    groups = defaultdict(list)
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    ET.register_namespace("image", IMAGE)
    page = ET.SubElement(sitemap, "url")
    ET.SubElement(page, "loc").text = BASE + "figures/"
    for entry in entries:
        groups[entry["report"]].append(entry)
        for view in entry["views"]:
            image = ET.SubElement(page, f"{{{IMAGE}}}image")
            ET.SubElement(image, f"{{{IMAGE}}}loc").text = BASE + "figures/" + view["stem"] + ".png"
    ET.ElementTree(sitemap).write(root / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    nav = "".join(f'<a href="#r{n}" title="{escape(items[0]["title"])}">{n}</a>'
                  for n, items in groups.items())
    body = []
    for n, items in groups.items():
        body.append(f'<h2 id="r{n}"><a href="../{n}/">{n} · {escape(items[0]["title"])}</a></h2>')
        body.extend(article(item, out) for item in items)
    cover = entries[0]["views"][0]["stem"]
    style = Path(__file__).with_name("figures.css").read_text()
    (out / "index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>List of Figures · Adapton reports</title>
<meta property="og:image" content="{BASE}figures/{cover}.png">
<link rel="canonical" href="{BASE}figures/">
<style>{style}</style></head>
<body id="top"><main>
<label id="report-appearance">Theme
<select><option value="light">Light</option><option value="dark">Dark</option><option value="auto" selected>Auto</option></select>
</label>
<header><a href="../">← Adapton implementation notes</a>
<h1>List of Figures</h1>
<p>{len(entries)} figures from {len(groups)} reports. Each pair shows the same figure as a vector and a bitmap.
The excerpts come from the paragraphs before and after each figure.</p>
<nav aria-label="Jump to report">{nav}</nav></header>
{highlights(sections)}
{chr(10).join(body)}
</main></body></html>""")
    (out / "manifest.json").write_text(json.dumps(entries, ensure_ascii=False, indent=2))


def build(root, series):
    write_index(root, collect(root, series))
