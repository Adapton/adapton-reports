"""Regenerate the GitHub and Pages editions from the audited measurements."""
import browser_cost
import crossover
import chunk_cost
import layout_cost
import visible_cost
import face_cost
import replacement
import hybrid
import extended as long_replay
from scope import audit as audit_scope
from chunks import audit as audit_chunks
from itertools import cycle
from scheduling import summarize
from sparse import recorded as sparse_recorded
from two_inputs import recorded as two_input_recorded
from indexed import audit as audit_indexed
from discovery import audit as audit_discovery
from rename import audit as audit_rename
from shadow import audit as audit_shadow
from last_use import check_later, load as load_last_use
import json
import math
import os
from statistics import mean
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
    ('Small chains', '5864394269b44f0fa28bc23e4a778fd5b84ff749', 52181300515, 'focused'),
    ('Main', '8c6cd82f91a147a3745b8bff45bb2c813a0c83e3', 52181905681, 'focused'),
    ('Matched', '7b0ec5322af4ab3e17db50fe6895b830bc0606a4', 52182191836, 'matched'),
    ('Extended', 'a0e9ac696ddd6b58eee2e81fe3ff298980205a19', 52181976444, 'focused'),
    ('Phases', '865f515029f198c3878fff85a40f261aa8510d92', 52185891384, 'phases'),
    ('Nested', 'd953a1abeb2a383742869804e91ff1b54dd2fd39', 52190026283, 'nested'),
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


replays = data('nested')
nested_rows = []
nested_actions = []
modes = ['Original', 'NestedDS', 'Prefix', 'Standing']
sizes = sorted({int(key.split('-')[0]) for key in replays})
for size in sizes:
    pair = [replays[f'{size}-{direction}'] for direction in ('forward', 'reverse')]
    for session in pair:
        for v in session.values():
            nested_actions.extend(v['actions'])
    for label, group in [('Same', slice(0, 3)), ('Changed', slice(3, 7))]:
        row = [f'{size:,}', label]
        for mode in modes:
            actions = [a for session in pair for a in session[mode]['actions'][group]]
            inside, check, frame = [mean(a[k] for a in actions) for k in ['nested', 'checking', 'frame']]
            row.append(f'{inside:.1f} / {check:.1f} / {frame:,.0f}')
        nested_rows.append(row)
nested_table = table(['Definitions', 'Type of a0', 'Whole expression', 'Nested DefStatics*', 'Prefix', 'Standing'], nested_rows)

# Compare the same four implementations in both panels. Each axis starts at zero.
largest = sizes[-1]
labels = ['Whole expression', 'Nested DefStatics*', 'Prefix', 'Standing']
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="560" height="456" viewBox="0 0 560 456" role="img" aria-labelledby="nested-title">',
         f'<title id="nested-title">Mean time inside answer at {largest:,} definitions. Each panel has its own scale.</title>',
         '<rect width="560" height="456" fill="#f3f7f6" rx="10"/>',
         '<g fill="#16323a" font-family="sans-serif" font-size="16">',
         f'<text x="20" y="30" font-size="19" font-weight="bold">Inside answer · {largest:,} definitions</text>',
         '<text x="20" y="54">Mean ms per edit · separate scales</text>']
for panel, (group, title) in enumerate([('preserve', 'a0 stays Int'), ('change', 'a0 changes type')]):
    values = [mean(a['nested'] for order in ('forward', 'reverse')
                   for a in replays[f'{largest}-{order}'][mode]['actions'][slice(0, 3) if panel == 0 else slice(3, 7)]) for mode in modes]
    step = 10 ** (math.floor(math.log10(max(values))) - 1)
    limit = math.ceil(max(values) / (2*step)) * (2*step)
    top = 90 + 188 * panel
    parts.append(f'<text x="20" y="{top}" font-weight="bold">{title}</text>')
    for tick in (0, 1, 2):
        x = 175 + 150*tick
        parts.append(f'<path d="M{x} {top+10}v144" stroke="#b3c6c5"/><text x="{x}" y="{top}" text-anchor="middle">{limit*tick/2:g}</text>')
    for index, (label, value) in enumerate(zip(labels, values)):
        y = top + 28 + 36*index
        color = ['#78899b', '#176996', '#127862', '#7a4982'][index]
        width = 300 * value / limit
        parts.append(f'<text x="20" y="{y+5}">{label}</text><rect x="175" y="{y-10}" width="{width:.2f}" height="20" rx="2" fill="{color}"/><text x="{183+width:.2f}" y="{y+5}">{value:,.1f}</text>')
nested_svg = '\n'.join(parts + ['</g></svg>']) + '\n'
Path('nested.svg').write_text(nested_svg)

local = data('local-cells')['400']
paired = summarize([Path("scheduling.jsonl.gz")])
schedule_rows = []
for i, run in enumerate(paired):
    times = [f"{run[k]['checking']:.1f} / {run[k]['frame']:.0f}" for k in ('first', 'last')]
    schedule_rows.append([str(i // 2 + 1), run['mode'], *times])

readers = load_last_use([Path('last-use.jsonl.gz')])
later = check_later()
read_rows = []
read_actions = []
for direction, replay in readers.items():
    for mode, result in replay.items():
        acts = result['actions']
        read_actions.extend(acts)
        timings = []
        for group in [acts[:3], acts[3:]]:
            timings.append(' / '.join(f"{mean(a[k] for a in group):,.1f}"
                                      for k in ['nested', 'checking', 'frame']))
        label = {'NestedDS': 'Nested DefStatics*', 'Prefix': 'Prefix', 'Standing': 'Standing'}[mode]
        read_rows.append([direction.split('-')[1].title(), label, *timings])

def repair_table(runs):
    rows = []
    actions = []
    for sample in ('400-forward', '1000-reverse'):
        size, _ = sample.split('-')
        replay = runs[sample]
        for key, label in [('Prefix', 'Prefix · walk'), ('PrefixDirect', 'Prefix · jump'),
                           ('Standing', 'Standing · walk'), ('StandingDirect', 'Standing · jump'),
                           ('NestedDS', 'Nested DefStatics*')]:
            run = replay[key]
            actions.extend(run['actions'])
            times = [f"{run['change'][k]:,.1f}" for k in ('nested', 'checking', 'frame')]
            rows.append([f"{int(size):,}", label, *times])
    return table(['Definitions', 'Repair', 'Inside answer', 'Checking', 'Frame'], rows, False), actions


sparse_runs = sparse_recorded()
sparse_table, sparse_actions = repair_table(sparse_runs)
audit_shadow()
two_input_table, two_input_actions = repair_table(two_input_recorded())

browser_runs = browser_cost.audit()
cost_headers = ['Order', 'Method', 'Paste', 'Digit', 'Type', 'Edits', 'Total', 'Lead']
extended_runs, probe = long_replay.load()
long_totals, long_phases, curves = long_replay.compare(extended_runs)
long_charts = [('session-cost', long_replay.chart(curves)), ('warm-cost', long_replay.chart(curves, True))]
hybrid_rows, hybrid_curves = hybrid.audit()
hybrid_chart = long_replay.chart(hybrid_curves).replace('session-title', 'hybrid-title').replace('Paste and edits', 'Linear paste and edits')
long_charts.append(('hybrid-cost', hybrid_chart))
long_charts = [(name, svg.replace('DefStatics', 'DefStatics*')) for name,svg in long_charts]
cross_fields, cross_charts = crossover.render()
chunk_rows, chunk_charts = chunk_cost.render()
cross_charts.extend(chunk_charts)
layout_rows, layout_charts = layout_cost.render()
cross_charts.extend(layout_charts)
visible_rows, visible_charts = visible_cost.render()
cross_charts.extend(visible_charts)
face_fields, face_charts = face_cost.render(table)
cross_fields.update(face_fields)
cross_charts.extend(face_charts)
import phase_cost
cross_charts.extend(phase_cost.charts())
import startup_cost
cross_charts.extend(startup_cost.charts())
long_charts.extend((n,Path(n+'.svg').read_text().strip()) for n in ['timers','requests'])
cross_fields['VISIBLE'] = table(['Program','Fresh B','Fresh A','DefStatics B','DefStatics A','Sustained','Audited edits'],visible_rows)
cross_fields['LAYOUT'] = table(['Schedule at K0','Trie','Initial B','Median A','A by order','Sustained','Measured 7','Model 100'],layout_rows)
cross_fields['SWEEP'] = table(['Schedule at D9 w1','Loop K','Initial B','Median A','First','Sustained','Measured 7','Model 31','Model 100'],chunk_rows)
long_charts.extend(cross_charts)
for filename, markup in long_charts:
    Path(filename + '.svg').write_text(markup + '\n')
paste_rows, paste_ratio, paste_medians = replacement.paste()
fields = {
    **cross_fields,
    'HYBRID': table(['Order', 'Hidden checker', 'Paste', 'Edits', 'Total', 'Median',
                     'First', 'Sustained', 'Saved'], hybrid_rows),
    'PASTERATIO': paste_ratio,
    'PASTEMEDIANS': paste_medians,
    'PASTEPAIRS': table(['Pair', 'First', 'Original finish', 'Original refresh',
                         'Selected finish', 'Selected refresh'], paste_rows),
    'WARMGROUPS': table(['Order', 'Hidden checker', 'Three digit edits', '28 type changes'],
                        replacement.warm(extended_runs)),
    'LONGTOTALS': table(['Order', 'Method', 'Paste', 'Edits', 'Total', 'Lead'], long_totals),
    'LONGPHASES': table(['Order', 'Method', 'Edit', 'Wait', 'Inside', 'Wrapper',
                        'Visible', 'Frame', 'Total'], long_phases),
    'HIDDENCOST': table(cost_headers, browser_cost.rows(browser_runs, 0)),
    'FRAMECOST': table(cost_headers, browser_cost.rows(browser_runs, 1)),
    'INDEXED': table(['Schedule', 'Reader', 'Build', 'Maintain index', 'Scan both trees'], audit_indexed()),
    'DISCOVERY': table(['Schedule', 'Reader', 'Scan (ms)', 'Inside answer (ms)', 'Frame (ms)'], audit_discovery()),
    'RENAME': table(['Schedule', 'Checked per pass', 'Inside answer (ms)', 'Frame (ms)'], audit_rename()),
    **{prefix + suffix: format(sparse_runs['1000-reverse'][key]['change'][metric], fmt)
       for prefix, key in [('WALK', 'Standing'), ('JUMP', 'StandingDirect'), ('NEST', 'NestedDS')]
       for suffix, metric, fmt in [('MS', 'nested', ',.1f'), ('FRAME', 'frame', ',.0f')]},
    'SPARSE': sparse_table,
    'TWO': two_input_table,
    'TWOCHECKS': 2 * len(two_input_actions),
    'TWOPARSES': sum(a['syntax'] for a in two_input_actions),
    'GAPCHECKS': 2 * len(sparse_actions),
    'GAPPARSES': sum(a['syntax'] for a in sparse_actions),
    'GAPREFRESH': ('Each action refreshed once.' if all(a['refreshes'] == 1 for a in sparse_actions)
                   else 'We retained all refreshes in the timings.'),
    'READERS': table(['Order', 'Inside answer', 'Digit edits', 'Type changes'], read_rows, False),
    'READCHECKS': 2 * len(read_actions),
    'READPARSES': sum(a['syntax'] for a in read_actions),
    'READLATE': sum(a['refreshes'] - 1 for a in read_actions),
    'SCHEDULE': table(['Run', 'Hidden scheduler', 'Start', 'End'], schedule_rows, False),
    'SCHEDCHECKS': sum(r['comparisons'] for r in paired),
    'SCHEDPARSES': sum(r['parses'] for r in paired),
    'LOCAL': table(pairs, [[f"{local[k]['statics']:.1f} / {local[k]['frame']:.0f}" for k in order]]),
    'NESTED': nested_table,
    'ANSWERS': 2 * len(nested_actions),
    'SYNTAX': sum(a['syntax'] for a in nested_actions),
    'EXTRA': sum(a['refreshes'] - 1 for a in nested_actions),
    'PRIMARY': table(['Definitions', 'Start · DefStatics', 'Start · Standing (full)',
                      'Start · Standing (focused)', 'End · DefStatics', 'End · Standing (fallback)'], primary),
    'MATCHED': table(['Definitions', 'DefStatics', 'Focused DefStatics', 'Focused Standing'], controls),
    'EXTENDED': table(['Definitions', 'Start · DefStatics', 'Start · Focused Standing',
                       'End · DefStatics', 'End · Standing (fallback)'], extended),
    'SWAPS': table(['Definitions', *pairs], swaps),
    'CHECKS': sum(s['comparisons'] for s in sessions),
    'PARSES': sum(len(a['syntax_checks']) for s in sessions for a in s['audit']),
    'SCOPE': table(['K', 'List', 'D0', 'D3', 'D6', 'D9'], audit_scope()),
    'CHUNKS': table(['K', 'Schedule', 'First chunk widths', 'Visits before', 'Visits with saved step'],
                    [[str(x) for x in row] for row in audit_chunks()]),
    'REFRESH': refresh,
    'RUNS': table(['Experiment', 'Driver', 'Actions run', 'Samples'], runs, False),
}
doc = Path('draft.md').read_text()
for key, value in fields.items():
    assert doc.count('@@' + key + '@@') == 1
    doc = doc.replace('@@' + key + '@@', str(value))
assert '@@' not in doc
# The static edition links into the corresponding standalone plot.
static_doc=re.sub(r'\]\(#pt-([a-z0-9-]+)-[0-9]+\)',r'](cost-\1.svg)',doc)
Path('README.md').write_text(static_doc)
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
for name, chart in long_charts + [('nested', nested_svg), ('swap', svg), ('sparse', Path('sparse.svg').read_text())]:
    html = re.sub(r'<figure>(?:(?!</figure>).)*?' + name + r'\.svg.*?</figure>', chart, html, flags=re.S)
html = re.sub(r'(<div class="sourceCode"[^>]*><pre class="sourceCode javascript".*?</div>)\s*(<blockquote>.*?</blockquote>)',
              r'<div class="listing">\1\2</div>', html, flags=re.S)

for key in crossover.SHAPES+['face'+shape for shape in crossover.SHAPES]+['initprefix','initstanding','inittags','controlmatched','controlcell','primer','chunkprefix','chunkstanding','layoutprefix','layoutstanding','visible']:
    group = [svg for name,svg in cross_charts if name.startswith('cost-'+key+'-')]
    if group:
        assert all(html.count(svg)==1 for svg in group)
        anchors = ''.join(f'<span class="anchor" id="pt-{name[5:]}-{n}"></span>'
                          for name,svg in cross_charts if name.startswith('cost-'+key+'-')
                          for n in range(17 if key=='controlmatched' else 11))
        html = html.replace(group[0], '<div class="models37">'+anchors+group[0])
        html = html.replace(group[-1],group[-1]+'</div>')
assert html.count('<!-- EDIT-TOUR -->')==1
html = html.replace('<!-- EDIT-TOUR -->',Path('edit-tour.html').read_text())
html += Path('controls.html').read_text()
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
    'introduction': ['what-should-hazel-reuse-when-you-edit-a-program','when-does-reusing-hazels-type-checks-pay-off'],
    'conclusion': ['recommendations'],
    'reproduction-and-implementation-notes': ['reproduction'],
}
for heading, ids in aliases.items():
    links = ''.join(f'<a id="{old}" class="anchor"></a>' for old in ids)
    assert f'id="{heading}"' in html
    html = re.sub(f'(?=<h[23] id="{heading}")', links, html)
# Load the interactive trace only on demand.
graph_intro = '<p><a href="graphs.html">Open the interactive 3D replays</a>'
assert html.count(graph_intro) == 1
html = html.replace(graph_intro, """<details style="margin:1em auto">
<summary style="cursor:pointer;color:var(--link);font-weight:600">Explore the 3D graphs here</summary>
<iframe title="Hazel graph replays" loading="lazy" src="graphs.html" style="border:0;width:100%;height:860px"></iframe>
</details>""" + graph_intro)
Path('index.html').write_text(Path('header.html').read_text() + html + '</main></body></html>\n')
