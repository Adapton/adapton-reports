"""Export the curated tour into an adapton-homepage gh-pages checkout."""
from html import escape
import json
from pathlib import Path
import shutil
import struct
import sys
import xml.etree.ElementTree as ET

from figures import BASE, IMAGE
from key_figures import select

HOME = "https://adapton.org/"
URL = HOME + "overview/"
TITLE = "How Adapton reuses work after an edit"


def export(site, home):
    assets = site / "figures"
    picks = select(json.loads((assets / "manifest.json").read_text()))
    target = home / "overview"
    target.mkdir(parents=True, exist_ok=True)
    sections, images, links, toc = [], [], [], []
    for index, section in enumerate(picks, 1):
        n = section["report"]
        report = BASE + n + "/"
        key = section["section"]
        heading = escape(section["title"])
        toc.append(f'<li><a href="#{key}">{heading}</a></li>')
        links.append(f'<a href="{report}">Report {n}</a>')
        plates = []
        for pic in section["pictures"]:
            label = pic["id"]
            full = BASE + "figures/#" + label
            for ext in (".png", ".svg"):
                shutil.copyfile(assets / (pic["stem"] + ext), target / (label + ext))
            with (target / (label + ".png")).open("rb") as f:
                w, h = struct.unpack(">II", f.read(24)[16:])
            images.append(URL + label + ".png")
            plates.append(f"""<figure>
<a href="{full}"><img src="{label}.png" width="{w}" height="{h}" alt="{escape(pic['alt'])}"></a>
<figcaption>{escape(pic['caption'])}
<a href="{full}">Full entry</a> · <a href="{label}.svg">SVG</a> · <a href="{label}.png">PNG</a></figcaption>
</figure>""")
        sections.append(f"""<section id="{key}">
<div class="step">{index:02d} / {len(picks):02d}</div>
<h2>{heading} <a href="#{key}" aria-label="Link to this section">#</a></h2>
<p><strong>{escape(section['idea'])}</strong> {escape(section['body'])}</p>
<div class="plates {key}">{chr(10).join(plates)}</div>
<blockquote cite="{report}"><p>{escape(section['quote'])}</p>
<cite><a href="{report}">Report {n}</a></cite></blockquote>
</section>""")
    metadata = {
        "@context": "https://schema.org", "@type": "TechArticle",
        "headline": TITLE, "url": URL, "image": images,
        "mainEntityOfPage": {"@type": "WebPage", "@id": URL,
                             "primaryImageOfPage": {"@type": "ImageObject", "url": images[1]}},
    }
    (target / "index.html").write_text(f"""<!doctype html>
<!-- Generated from tools/key_figures.json by adapton-reports/tools/export_overview.py. -->
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="Follow an edit from one changed cell through a demanded computation graph. See when repair pays off, how chunking changes the cost and how Hazel checks types.">
<link rel="canonical" href="{URL}">
<link rel="icon" href="../adapton-logo-bonsai-64.png">
<meta property="og:title" content="{TITLE}">
<meta property="og:type" content="article">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{images[1]}">
<script type="application/ld+json">{json.dumps(metadata, indent=2)}</script>
<style>{Path(__file__).with_name("overview.css").read_text()}</style></head>
<body id="top"><main>
<header><a class="brand" href="../"><img src="../adapton-logo-bonsai-64.png" width="48" height="48" alt="">adapton</a>
<h1>{TITLE}</h1>
<p>Change one number in a sorted list. Which parts of the sort have to run again?
Adapton is a way to write programs that remember how they got an answer and use that history to answer again after an edit.</p>
<nav aria-label="Overview sections"><ol>{''.join(toc)}</ol></nav></header>
{chr(10).join(sections)}
<section id="reading"><h2>Where to read more <a href="#reading" aria-label="Link to further reading">#</a></h2>
<p>Follow the examples in order through the original reports.</p>
<p>{' · '.join(links)}</p>
<p>For the comparisons with Salsa and Jane Street Incremental, start with
<a href="{BASE}030/">the paired Rust and OCaml experiments</a>.
Each comparison has its own baseline, so read the timings within each language.</p>
<p><a href="{BASE}figures/">All figures</a> · <a href="{BASE}">All reports</a> · <a href="#top">Back to top ↑</a></p></section>
</main></body></html>
""")
    ET.register_namespace("image", IMAGE)
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for url in (HOME, URL):
        page = ET.SubElement(sitemap, "url")
        ET.SubElement(page, "loc").text = url
    for image in images:
        node = ET.SubElement(page, f"{{{IMAGE}}}image")
        ET.SubElement(node, f"{{{IMAGE}}}loc").text = image
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(home / "sitemap.xml", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    export(Path(sys.argv[1]), Path(sys.argv[2]))
