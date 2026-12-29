"""Render the shared-item study from the checked per-call samples."""
from pathlib import Path
from itertools import cycle
from html import escape, unescape
from statistics import median
import re,os,subprocess
import crossover as c
from item_models import load,engines,names,titles
os.chdir(Path(__file__).resolve().parent)
cases=load()
c.NAMES.update(names)
c.STYLE.update(Ordinary=('#22599a',''),Adapton=('#ae410f',''))
def site_picture():
    # Plot the audited ranks. Adjacent sites can share a pixel.
    rows=['digit','type','fan','end','rename','missing']
    out=['<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="sites-title" viewBox="0 0 760 433">',
         '<title id="sites-title">Rechecked bodies and rebuilt summaries by position in the flat chain</title>',
         '<rect width="760" height="433" fill="#fcfbf7" rx="16"/>',
         '<g fill="#143542" font-family="system-ui,sans-serif" font-size="16">',
         '<text x="22" y="32" font-size="20" font-weight="bold">Where work happens · 1,600 bindings</text>',
         '<path d="M24 57h30" stroke="#176759" stroke-width="8"/><text x="64" y="62">Body rechecked</text>',
         '<path d="M251 57h30" stroke="#b54d1d" stroke-width="8"/><text x="291" y="62">Summary rebuilt</text>',
         '<text x="150" y="95">First</text><text x="400" y="95" text-anchor="middle">Middle</text>',
         '<text x="650" y="95" text-anchor="end">Final</text>']
    for i,t in enumerate(rows):
        c=cases[1600,t]['Ordinary']['audit']['contexts']
        y=121+53*i
        out.append(f'<text x="22" y="{y+10}">{titles[t]}</text>')
        for field,color,offset in [('sites','#176759',0),('sums','#b54d1d',16)]:
            ranks=sorted(c[field])
            a=b=ranks[0]
            spans=[]
            for point in ranks[1:]:
                if point!=b+1:
                    spans.append((a,b))
                    a=point
                b=point
            spans.append((a,b))
            out.append(f'<path d="M150 {y+offset}h500" stroke="#e6e9e5" stroke-width="8"/>')
            for a,b in spans:
                x=150+a*500/1601
                w=max(2.5,(b-a+1)*500/1601)
                out.append(f'<rect x="{x:.2f}" y="{y+offset-4}" width="{w:.2f}" height="8" fill="{color}"/>')
            out.append(f'<text x="734" y="{y+offset+5}" text-anchor="end" fill="{color}">{len(ranks):,}</text>')
    Path('item-sites.svg').write_text('\n'.join(out+['</g></svg>'])+'\n')
site_picture()
plots={}
def key(n,t):return f'item-{n}-{t}'
def lines(rows):return {m:(x['B'],x['A']) for m,x in rows.items()}
def chart(tag,title,values):
    svg=c.plot('cost-'+tag,title,values)
    Path('cost-'+tag+'.svg').write_text(svg+'\n')
    pair={m:line for m,line in values.items() if m!='Fresh'}
    close=c.plot('zoom-'+tag,title,pair,baseline='Ordinary',zoom=True)
    plots[tag]=svg+'<template>'+close+'</template>'

for (n,t),rows in cases.items():
    chart(key(n,t),f'{titles[t]} · {n:,} lets',lines(rows))

from pilot.fine97.results import read as counted
from pilot.refresh97 import results as pilot, components
evidence=Path('pilot/recorded97')
counted(200,1,evidence)
c.NAMES.update(Reads='Reads',Inner='Context',Fine='Binding')
c.STYLE.update(Reads=('#81511b','2 4'),Inner=('#7b4395','7 3'),Fine=('#007263',''))
for n in (5,50,200):
    samples=dict(zip(pilot.methods,pilot.summarize(n,evidence),strict=True))
    for col,kind in enumerate(('digit','type'),1):
        chart(f'local-{n}-{kind}',f'{kind.title()} edit · {n} inner lets',
              {m:(v[0],v[col]) for m,v in samples.items()})

def table(head,rows):
    return '\n'.join('| '+' | '.join(map(str,line))+' |' for line in [head,['---']*len(head),*rows])
def label(n,t):
    return f'[{titles[t]}](#pt-{key(n,t)}-1)'
def counts(n):
    out=[]
    for t in titles:
        if (n,t) not in cases:continue
        r=cases[n,t]
        a=r['Ordinary']['audit']
        g=r['Adapton']['audit']
        ctx=a['contexts']
        out.append([label(n,t),ctx['count'],a['bodies'],a['summed'],g['work']['lookups'],f"{ctx['stale']:,} / {ctx['expressions']:,}"])
    return table(['Edit','Items','Bodies each','Sums each','Graph reads','Stale contexts each'],out)
def costs(n):
    out=[]
    for t in titles:
        if (n,t) not in cases:continue
        v=lines(cases[n,t])
        beat=c.cross(v['Adapton'],v['Ordinary'])
        out.append([label(n,t),*[f'{v[m][0]:.2f} / {v[m][1]:.2f}' for m in engines],'Never' if beat is None else str(beat)])
    return table(['Edit','Fresh B / A','DefStatics B / A','Adapton B / A','Projected edits until Adapton beats DefStatics'],out)
def totals():
    rows=[]
    for t in list(titles)[1:]:
        group=cases[1600,t]
        row=[label(1600,t)]
        for m in engines:
            g=group[m];xs=g['observed']
            row.append(f"{median(xs):.2f} ({min(xs):.2f}–{max(xs):.2f})")
        rows.append(row)
    return table(['Trace','Fresh','DefStatics','Adapton'],rows)
def maxima():
    rows=[]
    for n in (1600,400,6400):
        for t in titles:
            if (n,t) not in cases:continue
            group=cases[n,t]
            rows.append([f'{n:,}',label(n,t),*[f"{group[m]['maximum']:.2f}" for m in engines]])
    return table(['Lets','Edit',*names.values()],rows)
doc=Path('draft.md').read_text()
localrows=[]
for size in (5,50,200):
    localrows.append([size]+[f'{row[3]:.2f}' for row in pilot.summarize(size,evidence)])
doc=doc.replace('{{localtotals}}',table(['Lets']+[c.NAMES[m] for m in pilot.methods],localrows))
samples=components.plot(evidence,Path('binding-demand.svg'))
demandrows=[[f'{size:,}']+[f'{v:.4f}' for v in pts]+[f'{a:.2f} / {b:.2f}' for a,b in runs]
            for size,pts,runs in samples]
doc=doc.replace('{{demandtable}}',table(['Lets','Point ms','Outer let ms','Map and elaboration ms','Scope search µs','Cached search µs'],demandrows))
for n in (1600,400,6400):
    if not any(size==n for size,t in cases):continue
    doc=doc.replace(f'{{{{counts{n}}}}}',counts(n)).replace(f'{{{{costs{n}}}}}',costs(n))
    doc=doc.replace(f'{{{{plots{n}}}}}', '@@'+' '.join(key(n,t) for t in titles if (n,t) in cases)+'@@')
doc=doc.replace('{{totals}}',totals()).replace('{{maxima}}',maxima())
assert '{{' not in doc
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
html=html.replace('<!-- REPLAY37 -->','''<details class="replay37"><summary>Explore the 3D graph here</summary><iframe title="Archival Hazel dependency graph, 400 definitions" loading="lazy" src="graphs.html#nametrie-0-0"></iframe></details>''')
for name in ('canopy','leaf','sections','roots'):
    html=html.replace(f'<p><a href="art-{name}.webp"><img', f'<p class="art37"><a href="art-{name}.webp"><img width="1536" height="1024"')
# Keep Pandoc's fragment IDs, including those in appendices and Artwork.
def section_link(match):
    start, fragment, title, end = match.groups()
    label = escape(unescape(re.sub(r'<[^>]*>', '', title)))
    return (f'{start}{title} <span class="section-links">'
            f'<a href="#{fragment}" aria-label="Link to {label}">#</a>'
            f'<button type="button" class="copyanchor" hidden '
            f'aria-label="Copy link to {label}">copy link</button></span>{end}')


html, linked = re.subn(r'(<h[23] id="([^"]+)"[^>]*>)(.*?)(</h[23]>)', section_link, html, flags=re.S)
assert linked == len(re.findall(r'<h[23]\b', html)), 'Check report heading links'
html+=Path('controls.html').read_text()
Path('index.html').write_text(Path('header.html').read_text()+html+'</main></body></html>\n')
