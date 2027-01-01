#!/usr/bin/env python3
"""Build the report series, Adapton implementation notes, as the site that GitHub Pages serves.

  python3 tools/make_report_site.py _site

reports/series.json lists the reports, newest number last. Report N lives at reports/NNN/index.html, one
standalone page. The site gets every report as it is, plus index.html, the series page: one card per
report, newest first, with a static illustration from report_thumbnails.py. A blurb is at most 50 words.

For an illustration of DCG behavior, the optional guide in adapton-consensus/standard/README.md and
tools/dcg_figures.py share Replayground’s node shapes, arrowheads and action colors.
Use page-unique SVG IDs, including in the first figure shared with the index.

For live drafts set "wip": true in the series entry and show the same status on the report.
To add a report: put its page at reports/NNN/index.html, add its entry to reports/series.json, push to main.
"""
import html, json, os, shutil, sys
from report_thumbnails import thumbnail
from report_theme import install
from figures import build as build_figures

out = sys.argv[1] if len(sys.argv) > 1 else "_site"
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
series = json.load(open(os.path.join(root, "reports", "series.json")))
if os.path.exists(out):
    if not os.path.isfile(os.path.join(out, ".nojekyll")):
        raise SystemExit("Use a fresh output directory")
    shutil.rmtree(out)
shutil.copytree(os.path.join(root, "reports"), out)
os.remove(os.path.join(out, "series.json"))

# Keep standalone historical sources intact. The quadtree has its own spatial legend.
from pathlib import Path
for name in ("017/index.html","023/index.html","024/astar-archive.html","025/index.html"):
    page = Path(out) / name
    markup = page.read_text()
    page.write_text(markup.replace("</body>", '<script type="module" src="../visual-legend.js"></script></body>'))

cards = []
for r in sorted(series, key=lambda r: -r["n"]):
    nnn = "%03d" % r["n"]
    page = os.path.join(root, "reports", nnn, "index.html")
    assert os.path.exists(page), f"report {r['n']} has no page at reports/{nnn}/index.html"
    words = len(r["blurb"].split())
    assert words <= 50, f"report {r['n']}: blurb is {words} words, at most 50"
    thumb = f'<a class="thumb" href="{nnn}/" tabindex="-1" aria-hidden="true">{thumbnail(r["n"])}</a>'
    e = html.escape
    status = ' · <span class="wip">work in progress</span>' if r.get("wip") else ""
    cards.append(
        f'<article>{thumb}<div><p class="meta">Report {r["n"]} · {e(r["kind"])} · {e(r["date"])}{status}</p>'
        f'<h2><a href="{nnn}/">{e(r["title"])}</a></h2><p class="sub">{e(r["subtitle"])}</p>'
        f'<p>{e(r["blurb"])}</p></div></article>')

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Adapton implementation notes</title>
<meta property="og:title" content="Adapton implementation notes">
<meta property="og:description" content="A numbered series of reports on implementing Adapton, from the Adapton consensus.">
<style>
:root{--bg:#fbfaf7;--paper:white;--ink:#1f2328;--muted:#56616d;--line:#e3e0d8;--accent:#6d28d9;--teal:#0e7490;--link:#1d4ed8}
@media(prefers-color-scheme:dark){:root{--bg:#15171a;--paper:#1d2024;--ink:#e8e6e3;--muted:#b1b8c2;--line:#39414a;--accent:#c4b5fd;--teal:#67e8f9;--link:#93c5fd}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.58 system-ui,sans-serif}
main{max-width:1020px;margin:auto;padding:32px 16px 80px}h1{font-size:2em;line-height:1.2;margin:0 0 8px}
a{color:var(--link);text-underline-offset:3px}.meta{color:var(--muted);margin:0 0 6px;font-size:.93em}
article{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:20px;align-items:center;background:var(--paper);
border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:9px;padding:16px 18px;margin:18px 0}
article h2{font-size:1.35em;line-height:1.25;margin:0 0 4px}article p{margin:6px 0;max-width:70ch}.sub{color:var(--muted)}
.thumb{display:block;border:1px solid var(--line);border-radius:6px;padding:6px;background:var(--bg)}
.thumb svg{width:100%;display:block}.thumb{--rose:#b73352;--gold:#9d5704}@media(prefers-color-scheme:dark){.thumb{--rose:#ff8098;--gold:#f5bc67}}
@media(max-width:710px){article{grid-template-columns:1fr}h1{font-size:1.72em}}
.wip{color:#b45309;font-weight:600}@media(prefers-color-scheme:dark){.wip{color:#f2cc60}}
</style></head><body><main>
<p class="meta"><a href="https://github.com/Adapton/adapton-consensus">Adapton consensus</a> · Implementation notes</p>
<h1>Adapton implementation notes</h1>
<p><a href="benchmarks/">Benchmark status</a> · <a href="figures/">List of Figures</a> · <a href="faq/">FAQ</a> · <a href="design-patterns/">Design patterns</a> · <a href="https://github.com/Adapton/adapton-reports/blob/main/related-work/README.md">Related work by year, including pre-2014 foundations</a></p>
<p class="meta">Reports on implementing Adapton: what the members measure, where their time goes, and what the next implementation should check. Newest first.</p>
CARDS
</main></body></html>
"""
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(PAGE.replace("CARDS", "\n".join(cards)))
open(os.path.join(out, ".nojekyll"), "w").close()
build_figures(Path(out), series)
install(Path(out))
print(f"{out}: {len(cards)} report(s)")
