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
GRAPHS = {'cpp:psac': 'PSAC++', 'rs:dd': 'Demanded'}
BLOCKS = {'cpp:direct': 'PSAC++', 'rs:direct': 'Demanded', 'rs:region': 'Region',
          'cpp:adapter': 'PSAC++ + buffer', 'rs:adapter': 'Standing block API'}
WALKS = {'cpp:walk': 'C++ cached walk', 'rs:walk': 'Rust cached walk'}


def read_trials(repo, revision, study):
    path = f'{revision}:docs/anderson/psac/{study}.csv'
    rows = subprocess.check_output(['git', '-C', repo, 'show', path], text=True)
    data = defaultdict(list)
    answers = {}
    for r in csv.DictReader(io.StringIO(rows)):
        policy = r.get('mode', r.get('policy'))
        build = r.get('run', r.get('build', '1'))
        if study in ('samples', 'inline'):
            panel = r['case'].split()[0].replace('BST', 'Filter') + ' · ' + r['layout']
            size = r['n']
        elif study in ('roots', 'rake'):
            panel = r['shape'].capitalize() + ' · ' + r['queries'] + ' queries'
            size = r['vertices']
            if policy == '0':
                policy = 'walk'
        elif study == 'bst':
            if r['batch'] != '1' or r['width'] not in ('0', '127'):
                continue
            panel = ['First build', 'Second build'][int(build)]
            size = r['n']
        else:
            panel = str(int(r['width']) // 1024) + ' KiB nodes'
            size = r['queries'] if study == 'ranges' else r['bytes']
        if build != '1' and study != 'bst':
            continue
        point = panel, int(size)
        i = int(r['step'])
        answer = r.get('answer', r.get('weighted_root_sum'))
        assert answer and answers.setdefault((point, i), answer) == answer, (study, point, i)
        row = data[point, r['port']+':'+policy, int(r['trial'])]
        assert len(row) == i
        row.append(int(r['ns']) + int(r.get('gc_ns', 0)))
    times = defaultdict(dict)
    for (point, policy, trial), row in sorted(data.items()):
        assert len(row) == 33
        series = times[point].setdefault(policy, [])
        assert len(series) == trial
        series.append(sum(row[1:]) / 32000)
    assert all(len(v) == (3 if study == 'samples' else 5)
               for group in times.values() for v in group.values())
    return times


def ratio(base, policy):
    return median(a / b for a, b in zip(base, policy, strict=True))


def draw(name, panels, numerator, axis):
    height = 190 + 360 * math.ceil(len(panels)/2)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{height}" font-family="DejaVu Sans">',
           '<rect width="100%" height="100%" fill="white"/>']

    def text(x, y, value, size=19, anchor='start', weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{weight}" fill="{INK}">{escape(str(value))}</text>')

    def line(points, color, width=2, dash='none'):
        coords = ' '.join(f'{x},{y}' for x, y in points)
        svg.append(f'<polyline fill="none" stroke="{color}" stroke-width="{width}" '
                   f'stroke-dasharray="{dash}" points="{coords}"/>')

    text(40, 48, 'Speedup', 34, weight=700)
    text(40, 86, 'Step time · log scale · 1× breaks even', 20)
    text(1060, 39, numerator, 23, 'middle', 700)
    line([(822, 51), (1298, 51)], INK)
    text(1060, 81, 'Policy step time', 23, 'middle')
    names = list(dict.fromkeys(k for _, _, curves in panels for k in curves))
    for i, title in enumerate(names):
        x = 40 + i * (1400 // len(names))
        line([(x, 127), (x+28, 127)], COLORS[i], 4, '8 4' if i % 2 == 0 else 'none')
        text(x+36, 134, title, 18)
    for j, (title, sizes, curves) in enumerate(panels):
        x, y = 110 + 710*(j%2), 210 + 360*(j//2)
        text(x, y-20, title, 23, weight=700)
        logs = [0] + [math.log10(v) for vs in curves.values() for v in vs]
        lo, hi = math.floor(min(logs)), math.ceil(max(logs))
        def pos(k, v):
            return x + 540*k/(len(sizes)-1), y+240*(hi-v)/(hi-lo)
        for tick in range(lo, hi+1):
            start = pos(0, tick)
            line([start, (x+540, start[1])], INK if tick == 0 else '#d9e4e7')
            text(x-10, start[1]+6, f'{10**tick:g}×', 16, 'end')
        for k, n in enumerate(sizes):
            text(pos(k, 0)[0], y+270, f'{n:,}', 17, 'middle')
        for key, values in curves.items():
            i = names.index(key)
            points = [pos(k, math.log10(v)) for k, v in enumerate(values)]
            line(points, COLORS[i], 3, '8 4' if i % 2 == 0 else 'none')
            for u, v in points:
                svg.append(f'<circle cx="{u}" cy="{v}" r="4" fill="white" stroke="{COLORS[i]}" stroke-width="3"/>')
    text(720, height-22, axis+' · measured points · median paired ratios over 32 steps', 20, 'middle')
    image = Rsvg.Handle.new_from_data((''.join(svg)+'</svg>').encode())
    image.get_pixbuf().savev(str(HERE.parent/'039'/(name+'-speedup.png')), 'png', [], [])


def generate(repo, revisions):
    summary = []
    for study, rev in revisions.items():
        times = read_trials(repo, rev, study)
        walk = study in ('roots', 'rake')
        baseline = 'walk' if walk else 'fresh'
        policies = {
            'samples': BLOCKS, 'inline': BLOCKS, 'rake': GRAPHS,
            'roots': {'cpp:psac': 'PSAC++', 'rs:4': 'Demanded jumps · 4', 'rs:64': 'Demanded comb · 64'},
            'splice': GRAPHS | WALKS,
            'ranges': GRAPHS | WALKS | {'cpp:index': 'C++ index', 'rs:index': 'Rust index'},
            'bst': GRAPHS | {'cpp:set': 'C++ set', 'rs:set': 'Rust set'},
        }[study]
        panels = []
        for title in sorted({p for p, n in times}, reverse=True):
            sizes = sorted(n for p, n in times if p == title)
            values = [times[title, n] for n in sizes]
            bases = [v['rs:'+baseline] for v in values]
            cpp = [v['cpp:'+baseline] for v in values]
            costs = [ratio(r, c) for r, c in zip(bases, cpp)]
            summary.append((study, title, sizes[-1], median(bases[-1]), median(cpp[-1]),
                            costs[-1], min(costs), max(costs)))
            if title.endswith('spread'):
                continue
            curves = {}
            for key, legend in policies.items():
                if title.startswith('Binary') and key == 'rs:64':
                    continue
                curves[legend] = [ratio(base, v[key]) for base, v in zip(bases, values)]
            panels.append((title, sizes, curves))
        if study == 'rake':
            rebuilt = []
            for title, sizes, curves in panels:
                values = [times[title, n] for n in sizes]
                rebuilt.append((title, sizes, {
                    legend: [ratio(v['rs:rebuild'], v[key]) for v in values]
                    for key, legend in GRAPHS.items()
                }))
            draw('rake', rebuilt, 'Rust contraction rebuild', 'Vertices')
        name = {'samples': 'worker', 'rake': 'rake-walk'}.get(study, study)
        axis = {'ranges': 'Queries per shuffle', 'bst': 'Initial keys',
                'splice': 'Input bytes'}.get(study, 'Vertices' if walk else 'Input elements')
        draw(name, panels, 'Rust parent walk' if walk else 'Rust Fresh scan', axis)
    forest, other = [], []
    labels = dict(rake='Unequal depth', roots='Equal depth', inline='Blocks', samples='Wide control',
                  splice='Prefix', ranges='Ranges', bst='Search tree')
    for study, title, n, rust, cpp, gain, low, high in summary:
        rows = forest if study in ("roots", "rake") else other
        rows.append(f'<tr><th>{labels[study]} · {title}</th><td>{n:,}</td><td>{rust:.3f}</td>'
                    f'<td>{cpp:.3f}</td><td>{gain:.2f}×</td><td>{low:.2f}–{high:.2f}×</td></tr>')
    return '\n'.join(forest), '\n'.join(other)
