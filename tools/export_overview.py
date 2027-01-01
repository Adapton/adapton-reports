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
TITLE = "What has to run again after an edit?"


def part(name):
    return Path(__file__).with_name("overview-" + name).read_text()


# The figure catalog keeps its report excerpts. The overview follows one edit.
def export(site, home):
    assets = site / "figures"
    picks = select(json.loads((assets / "manifest.json").read_text()))
    target = home / "overview"
    target.mkdir(parents=True, exist_ok=True)
    sections, images, links, toc = [], [], [], []
    by_key = {s["section"]: s for s in picks}
    chapters = json.loads(part("story.json"))
    for chapter in chapters:
        key = chapter["section"]
        label_text = escape(chapter["label"])
        story = "\n".join(f"<p>{text}</p>" for text in chapter["paragraphs"])
        section = by_key[key]
        n = section["report"]
        report = BASE + n + "/"
        key = section["section"]
        heading = escape(chapter["title"])
        toc.append(f'<li><a href="#{key}">{label_text}</a></li>')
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
<div class="step">{label_text}</div>
<h2>{heading} <a href="#{key}" aria-label="Link to this section">#</a></h2>
{story}
<div class="plates {key}">{chr(10).join(plates)}</div>
<a class="source" href="{report}">Read the experiment · Report {n} ↗</a>
</section>""")
        if key == "repair":
            sections.append(part("standing.html"))
            toc.append('<li><a href="#standing">Standing &amp; Regions</a></li>')
    if set(by_key) != {chapter["section"] for chapter in chapters}:
        raise ValueError("Overview chapters and figure selections disagree")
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
<link rel="stylesheet" href="../appearance.css">
<script src="../appearance.js" data-section="overview"></script>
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
<header><div class="mast"><a class="brand" href="../"><img src="../adapton-logo-bonsai-64.png" width="48" height="48" alt="">adapton</a>
<a href="{BASE}benchmarks/">Benchmarks</a><a href="{BASE}">Reports ↗</a></div>
<div class="hero"><div><div class="step">An illustrated introduction</div>
<h1>{TITLE}</h1>
<p>A scoreboard shows the fastest time across all heats. An official corrects a runner’s time. Does the scoreboard need to compare every runner again?</p>
<p>Adapton is a library for incremental computation. It remembers which results each calculation used. It can check the affected heat, reuse the others and stop if the heat winner’s time stays the same.</p>
<p class="hint" hidden id="hint">Step through the race. Try both corrections and watch what happens at the root.</p></div>
{part("demo.html")}</div>
<nav aria-label="Overview sections"><ol>{''.join(toc)}</ol></nav></header>
{chr(10).join(sections)}
<section id="reading"><h2>Which approach fits your program? <a href="#reading" aria-label="Link to further reading">#</a></h2>
<p>Start with the question the caller will ask. For occasional requests, let demand trigger repair. For a display that must stay current, register its answer with a Standing Group. If the connections also stay fixed, try a Region. Compare the whole session with Fresh, including any rebuilds.</p>
<p><a href="{BASE}benchmarks/">Find a benchmark and replay it</a> · <a href="{BASE}045/">Follow the race through a full sorting experiment</a></p>
<p>{' · '.join(links)}</p>
<p>For the comparisons with Salsa and Jane Street Incremental, start with
<a href="{BASE}030/">the paired Rust and OCaml experiments</a>.
Each comparison has its own baseline, so read the timings within each language.</p>
<p><a href="{BASE}figures/">All figures</a> · <a href="{BASE}">All reports</a> · <a href="#top">Back to top ↑</a></p></section>
</main><script>{part("demo.js")}</script></body></html>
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
