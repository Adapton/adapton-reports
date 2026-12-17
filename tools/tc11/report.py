"""Render the self-contained report and register it in the series."""
import json
from analyze11 import datasets, here
from cumulative import explorer

reports = here.parents[1]/'reports'
target = reports/'011'
target.mkdir(exist_ok=True)
css = (reports/'010/index.html').read_text().split('<style>')[1].split('</style>')[0]
title = 'When does incremental type checking pay off across ports?'
subtitle = 'One crossover explorer for eleven languages'
blurb = 'Explore the tradeoff between the first check and later edits. New Python and TypeScript runs vary both AST chunk size and trie depth. Compare those patterns with OCaml and Rust, or revisit the original nine graph-only sweeps.'
entry = dict(n=11,wip=True,title=title,subtitle=subtitle,date='2026-12-17',kind='Implementation study',blurb=blurb)
intro = """<h2 id="cumulative">Crossover explorer</h2>
<p>Pick a language, then a workload. The line starts at the first check and adds the median cost of one edit each time. A dot marks equal cumulative time. Select a row below the plot to compare two methods directly.</p>
<p><b>K6</b> targets 2⁶ = 64 definitions per AST chunk on average. A <b>depth sweep</b> varies the number of hash bits used to split the environment. D0 keeps all names in one leaf. D9 allows 512 leaves. Start with Python, hold K6 fixed and switch from large to scope to see what happens when names repeat.</p>"""
panel = explorer(datasets(),intro,'<p id="depth-guide" aria-live="polite"></p>')
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Adapton implementation notes</title><style>{css}</style></head>
<body><main id="top"><p class="meta"><a href="../">Adapton implementation notes</a> · Report 011 · 17 December 2026 · Implementation study · <span class="wip">work in progress</span></p>
<h1>{title}</h1><p class="meta">{subtitle}</p>
<nav><a href="#cumulative">Explorer</a><a href="#design">What we measured</a><a href="#preliminary">Preliminary findings</a><a href="#sources">Reproduction</a></nav>
{panel}
<h2 id="design">What we measured</h2>
<p><b>Which cost are we trying to recover?</b> The incremental checker builds a graph on its first run. It can recover that cost only if subsequent edits save enough time. Each line uses a measured first run plus a constant cost per edit. A fractional crossing estimates where the lines meet. The first strict saving occurs at the next whole edit. These estimates exclude pauses between edits.</p>
<p><b>Four depth sweeps.</b> In Python and TypeScript we ran 1,024 definitions at three AST levels and four depths. The OCaml and Rust runs from <a href="../010/#cumulative">Report 010</a> use 4,096 definitions at five levels and six depths. All four time the full result, including retrieval. A chunk looks up each input trie node once at most, checks local writes first and publishes changed paths together at exit.</p>
<p><b>What changes?</b> Definitions alternate between a literal and a consumer of that literal and the previous consumer. Large uses distinct names and six conditional terms per consumer. Shadow uses eight recurring names and a single addition. Both edit a literal without changing its type, switch it to a float, then restore it. Scope uses the same eight names but first hides a binder, so a use may resolve to an earlier definition.</p>
<p><b>Nine graph-only sweeps.</b> The <a href="../002/">original experiment</a> varies K alone on small and large programs. It times graph construction and repair, then checks the output separately. Python and TypeScript offer both experiments. The workload label identifies which one you are viewing. Comparisons always stay within a single workload and language.</p>
<p><b>Coverage.</b> Lean 4 and Fumola have type-checking history drivers. We have no comparable paired timings for them yet. The new adapters exercise existing engines and leave the <a href="https://github.com/Adapton/adapton-consensus/pull/25">v6 proposal</a> open. Agreement on type codes and error counts alone cannot establish that two uses resolve to the same binder.</p>
<h2 id="preliminary">Preliminary findings</h2>
<h3>Python · Does the fastest repair repay its build first?</h3>
<p>On large bodies, K3 D9 took 2.50 ms per edit, just ahead of K6 D0 at 2.65 ms. But the first results cost 83.66 and 12.69 ms respectively. K6 D0 beats fresh checking at the first edit. For K3 D9 to overtake K6 D0 would take about 475 edits, far beyond the 30 measured. Choose “Between incremental settings” to inspect that crossing.</p>
<h3>TypeScript · What if the lines never meet?</h3>
<p>On large bodies the fresh checker took 0.82 ms per edit. Even the fastest incremental setting took 1.28 ms and started higher. Try “No crossing with fresh” to see why. With recurring names, K6 D0 edged ahead on repair time in shadow, but the projected saving starts only at edit 224. Changing which binder is visible in scope erased that advantage.</p>
<h3>How much carries across ports?</h3>
<p>In all four depth sweeps, D0 gave the lowest observed median repair cost for both eight-name workloads. The deepest tested trie gave the lowest for large bodies. Name diversity and expression size vary together here. Holding one fixed while changing the other would help separate their effects.</p>
<h2 id="sources">Reproduction and limits</h2>
<p>Each new setting ran in five processes, with 30 edits per process. We checked every result against a fresh traversal. The graph-only archive uses three trials of nine edits. We take the median edit within a trial and then the median across trials. Fresh first and edit times are pooled separately by taking medians across settings. The dagger marks projections past the measured sequence.</p>
<p>The new adapters precompute symbol levels and hash bits, force chunk handles in order and use native maps for buckets. A full pass over handles still costs time when most chunks are clean. The original drivers use different schedules and data structures. Runtime warm-up, machines and problem sizes differ, so use the plots to compare settings within a port.</p>
<p><a href="https://github.com/Adapton/adapton-reports/tree/main/tools/tc11">Adapters, raw observations and reproduction steps</a> · <a href="#cumulative">Return to the explorer ↑</a></p>
</main></body></html>'''
(target/'index.html').write_text(page)
path = reports/'series.json'
entries = [e for e in json.loads(path.read_text()) if e['n']!=11]+[entry]
path.write_text(json.dumps(sorted(entries,key=lambda e:e['n']),ensure_ascii=False,indent=2)+'\n')
