"""Regenerate the GitHub and Pages editions from the audited measurements."""
import crossover, face_cost, phase_cost, startup_cost
from itertools import cycle
import os
import re
import subprocess
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)


def table(headers, rows, numeric=True):
    def line(row):
        return '| ' + ' | '.join(row) + ' |'
    rule = ['---:' if numeric else '---'] * len(headers)
    return '\n'.join(map(line, [headers, rule, *rows]))


fields, cross_charts = face_cost.render(table)
cross_charts.extend(phase_cost.charts())
cross_charts.extend(startup_cost.charts())
import family_cost
cross_charts.extend(family_cost.charts())
long_charts = [(n,Path(n+'.svg').read_text().strip()) for n in ['timers','requests']]
long_charts.extend(cross_charts)
for filename, markup in cross_charts:
    Path(filename + '.svg').write_text(markup + '\n')
doc = Path('technical.md').read_text()
for key, value in fields.items():
    assert doc.count('@@' + key + '@@') == 1
    doc = doc.replace('@@' + key + '@@', str(value))
assert '@@' not in doc
# The static edition links into the corresponding standalone plot.
static_doc=re.sub(r'\]\(#pt-([a-z0-9-]+)-[0-9]+\)',r'](cost-\1.svg)',doc)
Path('technical-github.md').write_text(static_doc)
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
for name, chart in long_charts:
    html = re.sub(r'<figure>(?:(?!</figure>).)*?' + re.escape(name) + r'\.svg.*?</figure>', chart, html, flags=re.S)
for key in ['face'+shape for shape in crossover.SHAPES]+['batchprefix','batchstanding','shortprefix','shortstanding','initprefix','initstanding','inittags','controlmatched','controlcell','primer']:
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
    'discussion': ['decision', 'discussion-and-recommendation', 'standing', 'does-standing-demand-help'],
    'introduction': ['what-should-hazel-reuse-when-you-edit-a-program','when-does-reusing-hazels-type-checks-pay-off'],
    'conclusion': ['recommendations'],
    'reproduction-and-implementation-notes': ['reproduction'],
}
for heading, ids in aliases.items():
    links = ''.join(f'<a id="{old}" class="anchor"></a>' for old in ids)
    assert f'id="{heading}"' in html
    html = re.sub(f'(?=<h[23] id="{heading}")', links, html)
Path('technical.html').write_text(Path('header.html').read_text() + html + '</main></body></html>\n')
