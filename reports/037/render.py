"""Regenerate the GitHub and Pages editions from the audited measurements."""
from itertools import cycle
import json
import os
import re
import subprocess
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)


def data(name):
    return json.loads(Path(name + '.json').read_text())


def table(headers, rows, numeric=True):
    def line(row):
        return '| ' + ' | '.join(row) + ' |'
    rule = ['---:' if numeric else '---'] * len(headers)
    return '\n'.join(map(line, [headers, rule, *rows]))


def timing(row):
    return f"{row['statics_ms']:.1f} / {row['frame_ms']:,.0f}"


main, matched, cells = map(data, ['focused', 'matched', 'cells'])
primary, extended = [], []
for size, session in main.items():
    modes = session['modes']
    n = int(size)
    if n <= 2500:
        primary.append([f'{n:,}'] + [timing(modes[m]['first']) for m in
                        ('DefStatics', 'Identity', 'Focused')] +
                       [timing(modes[m]['last']) for m in ('DefStatics', 'Focused')])
    else:
        extended.append([f'{n:,}'] + [timing(modes[m][k]) for k in ('first', 'last')
                                      for m in ('DefStatics', 'Focused')])

controls = [[f'{int(n):,}'] + [timing(s['modes'][m]['first']) for m in
             ('DefStatics', 'DefStatics focused', 'Focused')] for n, s in matched.items()]
order = ['DD', 'DS', 'SS', 'SD']
names = {'D': 'DefStatics', 'S': 'Standing'}
pairs = [' / '.join(names[x] for x in k) for k in order]
swaps = [[f'{int(n):,}'] + [f"{row[k]['statics']:.1f} / {row[k]['frame']:.0f}"
         for k in order] for n, row in cells.items()]
sessions = [*main.values(), *matched.values()]
extra = sum(len(s['extra_refreshes']) for s in sessions)
assert extra == len(matched['2000']['extra_refreshes']) == 3
refresh = ('Three actions in the matched run at 2,000 definitions refreshed twice, '
           'all at the end of the program. Counts agreed. We retained all measured time.')

experiments = [
    ('Pilot', '5864394269b44f0fa28bc23e4a778fd5b84ff749', 52181300515, 'focused'),
    ('Main', '8c6cd82f91a147a3745b8bff45bb2c813a0c83e3', 52181905681, 'focused'),
    ('Matched', '7b0ec5322af4ab3e17db50fe6895b830bc0606a4', 52182191836, 'matched'),
    ('Extended', 'a0e9ac696ddd6b58eee2e81fe3ff298980205a19', 52181976444, 'focused'),
    ('Phases', '865f515029f198c3878fff85a40f261aa8510d92', 52185891384, 'phases'),
    ('Cells', 'bec24fe26f2838c3482a51f7fcac3802726fa101', 52186320229, 'cells'),
]
repo = 'https://github.com/hazelgrove/hazel'
runs = [[label, f'[{sha[:8]}]({repo}/blob/{sha}/.browser17/cost37.py)',
         f'[{run}]({repo}/actions/runs/{run})', f'[{file}.json]({file}.json)']
        for label, sha, run, file in experiments]

# One common zero and one pixel scale for all four assignments.
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="540" height="260" viewBox="0 0 540 260" role="img" aria-labelledby="swap-title">',
       '<title id="swap-title">Mean checking time for first-literal edits at 1,500 definitions</title>',
       '<rect width="540" height="260" fill="#f3f7f6" rx="10"/>',
       '<g fill="#16323a" font-family="sans-serif" font-size="16">',
       '<text x="16" y="30" font-weight="bold">Checking time (ms) · 1,500 definitions</text>',
       '<text x="16" y="61">Visible / Hidden</text>']
for tick in range(0, 301, 100):
    x = 194 + tick
    svg.append(f'<path d="M{x} 72V242" stroke="#b3c6c5"/><text x="{x}" y="61" text-anchor="middle">{tick}</text>')
for i, (key, label) in enumerate(zip(order, pairs)):
    ms = cells['1500'][key]['statics']
    y = 96 + 41*i
    color = '#04735e' if key == 'DS' else '#687e91'
    svg.append(f'<text x="16" y="{y+5}">{label}</text><rect x="194" y="{y-11}" width="{ms}" height="22" rx="3" fill="{color}"/><text x="{202+ms:.2f}" y="{y+5}">{ms:.1f}</text>')
svg = '\n'.join(svg + ['</g></svg>']) + '\n'
Path('swap.svg').write_text(svg)

local = data('local-cells')['400']
fields = {
    'LOCAL': table(pairs, [[f"{local[k]['statics']:.1f} / {local[k]['frame']:.0f}" for k in order]]),
    'PRIMARY': table(['Definitions', 'Start · DefStatics', 'Start · Standing (full)',
                      'Start · Standing (focused)', 'End · DefStatics', 'End · Standing (fallback)'], primary),
    'MATCHED': table(['Definitions', 'DefStatics', 'Focused DefStatics', 'Focused Standing'], controls),
    'EXTENDED': table(['Definitions', 'Start · DefStatics', 'Start · Focused Standing',
                       'End · DefStatics', 'End · Standing (fallback)'], extended),
    'SWAPS': table(['Definitions', *pairs], swaps),
    'CHECKS': sum(s['comparisons'] for s in sessions),
    'PARSES': sum(len(a['syntax_checks']) for s in sessions for a in s['audit']),
    'REFRESH': refresh,
    'RUNS': table(['Experiment', 'Driver', 'Actions run', 'Samples'], runs, False),
}
doc = Path('draft.md').read_text()
for key, value in fields.items():
    assert doc.count('@@' + key + '@@') == 1
    doc = doc.replace('@@' + key + '@@', str(value))
assert '@@' not in doc
Path('README.md').write_text(doc)
html = subprocess.check_output(['pandoc', '-f', 'markdown+raw_html-simple_tables',
                                '-t', 'html5', '--wrap=none'], input=doc, text=True)
html = re.sub('<colgroup>.*?</colgroup>', '', html, flags=re.S)

# Stack wide tables on phones, keeping each value beside its header.
def label_cells(match):
    markup = match.group()
    headings = re.findall(r'<th[^>]*>([^<]+)</th>', markup)
    labels = cycle(headings)
    return re.sub(r'<td(?=[ >])', lambda _: f'<td data-label="{next(labels)}"', markup)


html = re.sub(r'<table[^>]*>', '<table>', html)
html = re.sub('<table>.*?</table>', label_cells, html, flags=re.S)
html = html.replace('<table>', '<div class="scroll" tabindex="0"><table>').replace('</table>', '</table></div>')
html = re.sub(r'<figure>.*?swap\.svg.*?</figure>', svg, html, flags=re.S)
html = re.sub(r'(<div class="sourceCode"[^>]*><pre class="sourceCode javascript".*?</div>)\s*(<blockquote>.*?</blockquote>)',
              r'<div class="listing">\1\2</div>', html, flags=re.S)

# Preserve the published shortcuts to parts of the study that still have a counterpart.
aliases = {
    'techniques-and-experimental-setup': ['modular', 'modular-editors-and-defstatics'],
    'does-keeping-the-syntax-help': ['can-an-early-edit-stop-at-the-first-binding',
                                     'can-hazel-avoid-rebuilding-the-unchanged-syntax',
                                     'compare-early-and-late-edits'],
    'what-if-defstatics-gets-the-same-parser': ['let-defstatics-use-the-same-parser'],
    'does-the-advantage-survive-on-larger-programs': ['beyond-2500-definitions'],
    'did-the-answers-agree': ['how-we-checked-the-answers', 'equivalence-on-the-replayed-edits'],
    'discussion': ['decision', 'discussion-and-recommendation', 'standing', 'does-standing-demand-help'],
    'why-does-focused-standing-check-an-early-edit-faster-wip': ['where-defstatics-spends-its-time',
                                                                'swap-one-cell-at-a-time'],
    'conclusion': ['recommendations'],
    'reproduction-and-implementation-notes': ['reproduction'],
}
for heading, ids in aliases.items():
    links = ''.join(f'<a id="{old}" class="anchor"></a>' for old in ids)
    assert f'id="{heading}"' in html
    html = re.sub(f'(?=<h[23] id="{heading}")', links, html)
Path('index.html').write_text(Path('header.html').read_text() + html + '</main></body></html>\n')
