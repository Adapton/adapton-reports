"""Regenerate the main article and the separate reference measurements."""
from pathlib import Path
import os, re, json, subprocess, sys
from statistics import median
from itertools import cycle
import crossover as c
os.chdir(Path(__file__).resolve().parent)
subprocess.run([sys.executable,'technical.py'],check=True)
data=json.loads(Path('followup.json').read_text())
models=json.loads(Path('models.json').read_text())
c.NAMES.update(Ordinary='DefStatics',Split='Standing pieces',Fold='Standing fold')
c.STYLE.update(Ordinary=('#22599a',''),Split=('#923366','3 3'),Fold=('#923366','3 3'))
names=dict(Ordinary='Ordinary',Cold='Fresh',PrefixWasm='Prefix',StandingWasm='Standing',StandingWasmSplit='Split',StandingWasmFold='Fold')
plots={}
def chart(key,title,lines):
    base='Fresh' if 'Fresh' in lines else 'Ordinary'
    slug='cost-'+key
    svg=c.plot(slug,title,lines,baseline=base)
    Path(slug+'.svg').write_text(svg+'\n')
    plots[key]=svg
for kind,title in [('mixed','All seven edits'),('digits','Same type'),('type','Type changes')]:
    chart('pair-'+kind,title,{names[k]:(v['B'],v['A']) for k,v in models['two400-'+kind].items()})
for tag,sh,key,title in [
 ('400-split-pair','two','pieces','Visible cell · evaluator requests'),
 ('400-scoped-pair','rename99','middle','Rename · reader in let 199'),
 ('400-scoped-pair','rename199','last','Rename · reader in let 399'),
 ('400-fold-pair','end','finish','Final expression · cached finishing'),
 ('400-fan','fan','many','50 readers · 400 definitions'),
 ('1600-scaled','two','sparse','One distant reader · 1,600 definitions'),
 ('1600-scaled','fan','large','50 readers · 1,600 definitions')]:
    if tag not in data:continue
    field='cell' if key=='pieces' else 'check'
    lines={}
    for engine,runs in data[tag][sh].items():
        if sh=='fan' and engine=='StandingWasm':continue
        actions=[runs[i]['actions'] for i in ['1','2']]
        lines[names[engine]]=median(a[0][field] for a in actions),median(x[field] for a in actions for x in a[1:])
    chart(key,title,lines)
doc=Path('draft.md').read_text()
def group(m):
    keys=m[1].split()
    assert all(k in plots for k in keys)
    return '\n\n'.join('!['+k+'](cost-'+k+'.svg)' for k in keys)
pattern=r'@@([a-z0-9 -]+)@@'
Path('README.md').write_text(re.sub(r'\]\(#pt-([a-z0-9-]+)-[0-9]+\)',r'](cost-\1.svg)',re.sub(pattern,group,doc)))
html=subprocess.check_output(['pandoc','-f','markdown+raw_html-simple_tables-citations','-t','html5','--wrap=none'],input=doc,text=True)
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
def embed(m):
    keys=m[1].split()
    anchors=''.join(f'<span class="anchor" id="pt-{k}-{i}"></span>' for k in keys for i in range(11))
    return '<div class="models37">'+anchors+''.join(plots[k] for k in keys)+'</div>'
html=re.sub('<p>'+pattern+'</p>',embed,html)
assert '@@' not in html
tour=Path('edit-tour.html').read_text().replace("href='#pt-'","href='technical.html#pt-'")
html=html.replace('<!-- EDIT-TOUR -->',tour)
html+=Path('controls.html').read_text()
html+='<script>if(location.hash.startsWith("#pt-")&&!document.getElementById(location.hash.slice(1)))location.replace("technical.html"+location.hash)</script>'
Path('index.html').write_text(Path('header.html').read_text()+html+'</main></body></html>\n')
