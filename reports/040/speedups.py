"""Report 040. Run via 039/render.py with PyGObject and librsvg installed."""
import csv
import io
import math
import subprocess
from collections import defaultdict
from pathlib import Path
from statistics import median
from xml.sax.saxutils import escape

import gi
gi.require_version("Rsvg", "2.0")
from gi.repository import Rsvg

HERE = Path(__file__).parent
INK = '#18384a'
COLORS = ['#7546a2', '#c74709', '#2176ad', '#008162', '#b11f68', '#657d16']
from itertools import accumulate

SEQ = 'Baseline/Seq'
CORRECTED = 'Baseline/Seq corrected'
BLOCKS = {'cpp:direct': 'PSAC/blocks', 'rs:direct': 'Adapton/Demanded',
          'rs:region': 'Adapton/Region', 'cpp:adapter': 'PSAC/buffer',
          'rs:adapter': 'Adapton/ByteBlocks'}
PREFIX = {'cpp:psac': 'PSAC/sequence', 'rs:dd': 'Adapton/suffix'}
FOREST = {'cpp:psac': 'PSAC/contraction', 'rs:dd': 'Adapton/rounds'}
TREE = {'cpp:psac': 'PSAC/BST', 'rs:dd': 'Adapton/BST'}
TRIALS = {'samples': 3, 'first_use': 7}


def read(repo, revision, study):
    raw = subprocess.check_output(['git', '-C', repo, 'show',
            f'{revision}:docs/anderson/psac/{study}.csv'], text=True)
    study = study.removeprefix('seq-')
    rows = defaultdict(list)
    answers = {}
    for r in csv.DictReader(io.StringIO(raw)):
        if study == 'prime' and r['case'] not in ('list','filter'):
            continue
        number = int(r['trial'])
        step = int(r['step'])
        key = r.get('port', '') + ':' + r.get('mode', r.get('policy', ''))
        elapsed = int(r['ns']) + int(r.get('gc_ns', r.get('gc', 0)))
        if study in ('prime', 'first_use'):
            panel = r['case'].title()
            key = (r.get('system') or r['variant']) + ':' + r['condition']
            if not step:
                elapsed += int(r['pre'])
            size = 1048576
        elif study in ('samples', 'inline'):
            panel = (r['case'].split()[0].replace('BST', 'Filter'), r['layout'], int(r['run']))
            size = int(r['n'])
        elif study in ('splice', 'ranges'):
            panel = (int(r['width']), int(r['run']))
            size = int(r['bytes'] if study == 'splice' else r['queries'])
        elif study == 'bst':
            panel = (int(r['batch']), int(r['build']))
            size = int(r['n'])
            if key in TREE:
                key += ':' + r['width']
        else:
            panel = r['shape'].capitalize() + ' · ' + r['queries'] + ' queries'
            size = int(r['vertices'])
            if key == 'rs:0':
                key = 'rs:walk'
        point = panel, size
        obs = r.get('answer', r.get('weighted_root_sum', r.get('hash')))
        assert obs and answers.setdefault((point, step), obs) == obs, (study, point, step)
        run = rows[point, key, number]
        assert len(run) == step
        run.append(elapsed)
    series = defaultdict(dict)
    for (point, key, number), run in sorted(rows.items()):
        assert len(run) == (257 if study == 'rake-long' else 33)
        trials = series[point].setdefault(key, [])
        assert len(trials) == number
        trials.append(run)
    assert all(len(t) == TRIALS.get(study, 5) for p in series.values() for t in p.values())
    return series


def steps(runs):
    return [sum(r[1:]) / (len(r)-1) / 1000 for r in runs]


def cumulative(runs):
    return [median(xs)/1e6 for xs in zip(*(accumulate(r) for r in runs), strict=True)]


def cross(a, b):
    start = 1 + max((i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x >= y), default=-1)
    return start if start < len(a) else None


def ratio(a, b):
    return median(x/y for x, y in zip(steps(a), steps(b), strict=True))


def draw(name, panels, axis, metric='Cross-over', baseline=None):
    labels = list(dict.fromkeys(k for _, _, curves in panels for k in curves))
    assert all(k.startswith(('PSAC/', 'Adapton/', 'Baseline/')) for k in labels)
    assert len(labels) <= 6
    top = 210 if len(labels) <= 3 else 248
    height = top + 350 * math.ceil(len(panels)/2) - 15
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{height}" font-family="DejaVu Sans">',
           '<rect width="100%" height="100%" fill="white"/>']
    def text(x, y, value, size=19, anchor='start', weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{weight}" fill="{INK}">{escape(str(value))}</text>')

    def line(points, color, width=2, dash='none'):
        coords = ' '.join(f'{x},{y}' for x, y in points)
        svg.append(f'<polyline fill="none" stroke="{color}" stroke-width="{width}" '
                   f'stroke-dasharray="{dash}" points="{coords}"/>')

    text(40, 48, metric, 34, weight=700)
    detail = 'Repair only · 1× breaks even' if baseline else 'Lower is faster · startup included' if metric != 'Step time (µs)' else 'Lower is faster · startup excluded'
    text(40, 85, detail+' · log scale', 21)
    if baseline:
        text(1060, 38, baseline+' step time', 22, 'middle', 700)
        line([(832, 51), (1288, 51)], INK)
        text(1060, 81, 'Policy step time', 22, 'middle')
    elif metric == 'Cross-over':
        text(1040, 60, 'Cumulative milliseconds through each step', 23, 'middle')
    styles = {}
    palette = {'PSAC': ['#70469a','#ac2261','#533a70'],
               'Adapton': ['#007466','#0067ae','#a74300'],
               'Baseline': [INK,'#946422','#595d70']}
    for i, title in enumerate(labels):
        x, y = 40 + 470*(i%3), 121 + 38*(i//3)
        engine = title.split('/')[0]
        color = palette[engine].pop(0)
        dash = {'PSAC':'10 5', 'Adapton':'none', 'Baseline':'3 4'}[engine]
        styles[title] = color, dash
        line([(x, y), (x+48, y)], color, 5, dash)
        text(x+60, y+7, title, 21)
    for j, (title, sizes, curves) in enumerate(panels):
        x, y = 115+710*(j%2), top+350*(j//2)
        text(x, y-20, title, 22, weight=700)
        logs = [math.log10(v) for vs in curves.values() for v in vs]
        if baseline:
            logs.append(0)
        lo, hi = math.floor(min(logs)), math.ceil(max(logs))
        hi = max(lo+1, hi)

        def pos(k, v):
            return x+540*k/(len(sizes)-1), y+235*(hi-v)/(hi-lo)

        for tick in range(lo, hi+1):
            left, right = pos(0, tick), pos(len(sizes)-1, tick)
            line([left, right], INK if baseline and tick == 0 else '#d9e4e7')
            text(x-10, left[1]+6, f'{10**tick:g}'+('×' if baseline else ''), 17, 'end')
        stride = max(1, (len(sizes)-1)//8)
        for k, n in enumerate(sizes):
            if k % stride == 0 or k == len(sizes)-1:
                text(pos(k, 0)[0], y+263, f'{n:,}', 17, 'middle')
        for key, values in curves.items():
            assert len(values) == len(sizes)
            color, dash = styles[key]
            points = [pos(k, math.log10(v)) for k, v in enumerate(values)]
            line(points, color, 3.5, dash)
            for u, v in points[::stride]:
                svg.append(f'<circle cx="{u}" cy="{v}" r="4" fill="white" stroke="{color}" stroke-width="3"/>')
    text(720, height-22, axis + ' · ' + ('median paired ratios' if baseline else 'median across trials'), 20, 'middle')
    image = Rsvg.Handle.new_from_data((''.join(svg)+'</svg>').encode())
    image.get_pixbuf().savev(str(HERE.parent/'039'/(name+'.png')), 'png', [], [])


def comparison(d, panel, title, policies, base=None):
    sizes = sorted(n for k, n in d if k == panel)
    assert len(sizes) > 1, panel
    curves = {}
    for key, label in policies.items():
        points = [d[panel, n] for n in sizes]
        curves[label] = [ratio(p[base], p[key]) if base else median(steps(p[key])) for p in points]
    return title, sizes, curves


def session(point, title, policies):
    curves = {label:cumulative(point[key]) for key, label in policies.items()}
    return title, range(len(next(iter(curves.values())))), curves


def generate(repo, revisions):
    forest, other = [], []

    def compare(d, panel, title, policies, baseline='fresh'):
        # The opening table is the only comparison of the two Fresh implementations.
        sizes = sorted(n for k, n in d if k == panel)
        pairs = [(d[panel,n]['rs:'+baseline], d[panel,n]['cpp:'+baseline]) for n in sizes]
        gains = [ratio(a, b) for a, b in pairs]
        rs, cpp = (median(steps(t)) for t in pairs[-1])
        rows = forest if baseline == 'walk' else other
        rows.append(f'<tr><th>{title}</th><td>{sizes[-1]:,}</td><td>{rs:.3f}</td>'
                    f'<td>{cpp:.3f}</td><td>{gains[-1]:.2f}×</td><td>{min(gains):.2f}–{max(gains):.2f}×</td></tr>')
        return comparison(d, panel, title, policies)

    for study in ('inline', 'samples'):
        d = read(repo, revisions[study], study)
        stem = 'worker' if study == 'samples' else study
        cases = ('List','Filter')
        speed, batch, total = [], [], []
        for case in cases:
            for layout in ('single','cluster','spread'):
                key = case, layout, 1
                title = ('Wide ' if study == 'samples' else '')+case+' · '+layout
                series = compare(d,key,title,BLOCKS)
                if layout == 'single':
                    speed.append(series)
                if layout != 'single':
                    batch.append(comparison(d,key,title,BLOCKS))
            for run in (0,1):
                total.append(session(d[(case,'single',run),1048576],case+(' · first build',' · second build')[run],
                                     dict(list(BLOCKS.items())[:3])))
        draw(stem+'-speedup', speed, 'Input elements', 'Step time (µs)')
        draw(stem+'-batches', batch, 'Input elements · 256 writes', 'Step time (µs)')
        draw(stem+'-crossover', total, 'Single edits · 1,048,576 elements')

    for study in ('splice', 'ranges'):
        d = read(repo, revisions['seq'], 'seq-'+study)
        policies = PREFIX if study == 'ranges' else PREFIX | {'rs:dd':'Adapton/prefix'}
        all_modes = {'cpp:seq':SEQ} | policies
        axis = 'Queries per shuffle' if study == 'ranges' else 'Input bytes'
        speed, total, times = [], [], []
        for w in (1024,4096):
            title = ('Ranges' if study == 'ranges' else 'Prefix')+f' · {w//1024} KiB nodes'
            speed.append(comparison(d,(w,1),title,policies,'cpp:seq'))
            times.append(comparison(d,(w,1),title,all_modes))
            n = 1024 if study == 'ranges' else 1048576
            total.append(session(d[(w,1),n],title,all_modes))
        draw(study+'-speedup',speed,axis+' · second build','Speedup',SEQ)
        draw(study+'-crossover',total,'Shuffles · second build · 1 MiB'+(' · 1,024 queries' if study=='ranges' else ''))
        if study == 'ranges':
            draw('ranges-time',times,axis+' · second build','Step time (µs)')

    d = read(repo, revisions['bst'], 'bst')
    fixed = {k+':127':v for k,v in TREE.items()}
    draw('bst-speedup',[compare(d,(1,i),'BST · '+label,fixed) for i,label in enumerate(('first build','second build'))],
         'Initial keys · single insert or delete · capacity 127','Step time (µs)')
    sizes, tuned, totals = [], [], []
    for batch in (1,16):
        point = d[(batch,1),1048575]
        title = f'{batch} key' + ('s' if batch > 1 else '') + ' per step'
        caps = sorted(int(k.split(':')[-1]) for k in point if k.startswith('rs:dd:'))
        widths = {label: [cumulative(point[k+':'+str(w)])[-1] for w in caps] for k,label in TREE.items()}
        sizes.append((title,caps,widths))
        best = {k+':'+str(caps[widths[v].index(min(widths[v]))]):v for k,v in TREE.items()}
        totals.append(session(point,title,fixed))
        tuned.append(session(point,title,best))
    draw('bst-width',sizes,'Leaf capacity · second build · 32 steps','Session time (ms)')
    draw('bst-crossover',totals,'Steps · 1,048,575 keys · capacity 127 · second build')
    draw('bst-tuned-crossover',tuned,'Steps · 1,048,575 keys · minimum-total capacities · second build')

    for study in ('roots','rake','rake-long'):
        d = read(repo,revisions[study.split('-')[0]],study)
        panels = sorted({p for p,n in d}, key=lambda p: (p.startswith('Binary'),int(p.split()[2])))
        speed, total, times, widths, sessions = [], [], [], [], []
        if study == 'rake':
            replay = read(repo,revisions['seq'],'seq-rake')
        for panel in panels:
            policies = FOREST
            if study == 'roots':
                policies = {'cpp:psac':'PSAC/contraction','rs:4':'Adapton/jumps'}
                if panel.startswith('Comb'):
                    policies['rs:64'] = 'Adapton/layers'
                    modes = {'rs:'+w:'Adapton/layers '+w for w in ('16','64','256')}
                    widths.append(comparison(d,panel,panel,modes))
                    sessions.append(session(d[panel,65536],panel,modes))
                times.append(compare(d,panel,'Equal · '+panel,policies,'walk'))
            if study == 'rake':
                compare(d,panel,'Unequal · '+panel,policies,'walk')
                speed.append(comparison(replay,panel,panel,policies,'cpp:seq'))
                policies = {'cpp:seq':CORRECTED} | policies
                times.append(comparison(replay,panel,panel,policies))
            source = replay if study == 'rake' else d
            total.append(session(source[panel,65536],panel,policies))
        if study == 'roots':
            draw('roots-control-speedup',widths,'Vertices · equal depth','Step time (µs)')
            draw('roots-control-crossover',sessions,'Swaps · equal depth · 65,536 vertices')
            draw('roots-speedup',times,'Vertices','Step time (µs)')
        if study == 'rake':
            draw('rake-speedup',speed,'Vertices','Speedup',CORRECTED)
            draw('rake-walk-speedup',times,'Vertices','Step time (µs)')
        draw(study+'-crossover',total,'Swaps · 65,536 vertices')

    for study, name in [('prime','prime-rs'), ('first_use','first-use')]:
        d = read(repo,revisions[study],study)
        modes = {'psac:cold':'PSAC/cold','psac:tiny':'PSAC/primed',
                 'region:cold':'Adapton/Region cold','region:tiny':'Adapton/Region primed'} if study == 'prime' else {
                 'wide:cold':'PSAC/wide','matched:cold':'PSAC/matched','inline:cold':'PSAC/inline'}
        draw(name,[session(d[case,1048576],case,modes) for case in ('List','Filter')],
             'Single edits · prelude and collection included')
    return '\n'.join(forest), '\n'.join(other)
