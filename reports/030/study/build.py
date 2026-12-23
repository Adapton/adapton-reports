"""Build the manuscript from port samples and verified reader excerpts."""
from pathlib import Path
import sys, json
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'polished'))
from comparison import comparisons
import quickhull, blocks, binding, control, demand
from statistics import median
from results import cases, summarize, reference, lead
rows=[]
table=[]
for d,n,w in cases():
    row=summarize(d,n,w)
    rows.append(row)
    x=row['curves']
    for c in [k for k in x if k in ('adapton','general','bespoke')]:
        extra=f"{x['incremental'][-1]/x[c][-1]:.2f}×" if d=='rust' else '—'
        a=x[c]
        first=next((i for i,v in enumerate(a) if v<x['fresh'][i]),'—')
        table.append(f"""<tr><td><button data-case="{row['key']}">{row['label']}</button></td>
<td>{c.title()}</td><td>{reference(d,n,w,c)}</td>
<td>{x['fresh'][-1]/a[-1]:.2f}× / {lead(a,x['fresh'])}</td>
<td>{first}</td><td>{x['peer'][-1]/a[-1]:.2f}×</td><td>{lead(a,x['peer'])}</td><td>{extra}</td>
<td><a href="polished/{row['key']}.json">runs</a></td></tr>""")
assert len(rows)==13 and len(table)==24
s=(root/'template.html').read_text()
replay = (root/'hull-reader.html').read_text().replace('/*ENDPOINT*/',(root/'hull-reader.json').read_text())
timings = json.loads((root/'semantic.json').read_text())
assert all(len(runs)==24 and all(len(run)==121 for run in runs) for runs in timings.values())
costs = {k:median(map(sum,v))/1000 for k,v in timings.items()}
qtable,qdata=quickhull.render()
qroot=root.parent/'polished'
qhtml=(qroot/'hull.html').read_text().replace('@@HULLTABLE@@',qtable).replace('@@HULLJS@@',(qroot/'hull.js').read_text().replace('@@HULLDATA@@',qdata))
for key,value in dict(BINDING=binding.render(),DEMAND=demand.render(rows),MATRIX=blocks.render(rows,"matrix"),QUAD=blocks.render(rows,"quad"),CONTROL=control.render(rows),QUICKHULL=qhtml,COMPARISONS=comparisons(),REPLAY=replay,
                      COSTS=''.join(f'<tr><td>{label}</td><td>{costs[k]:.2f} µs</td></tr>'
                                    for k,label in [('fresh','Fresh'),('adapton','Adapton'),
                                                    ('latest','Incremental · ordered read'),
                                                    ('twice','Incremental · two stabilizations')]),
                      TABLE=''.join(table),DATA=json.dumps(rows,separators=(',',':')),EXPLORER=(root.parent/'polished/chart.js').read_text(),LISTINGS=(root.parent/'polished/listings.html').read_text()).items():
    assert s.count('@@'+key+'@@')==1
    s=s.replace('@@'+key+'@@',value)
assert '@@' not in s
from tour import generate, endpoints, margins, coverage
plots = generate()
brief = (root/"brief.html").read_text().replace("@@ENDPOINTS@@", endpoints(plots) + margins(plots))
brief = brief.replace("@@COVERAGE@@", coverage(plots))
import browser_scope
web = browser_scope.load()
brief = brief.replace('@@BROWSER@@', browser_scope.render(web, len(plots)))
plots.extend(web)
import fixed
matched = fixed.load()
brief = brief.replace('@@FIXED@@', fixed.render(matched, len(plots)))
plots.extend(matched)
scope_methods = {'values':'Adapton · Fixed values','peer':'Incremental',
                 'general':'Adapton · General','bespoke':'Adapton · Bespoke',
                 'fixed-general':'Adapton · Fixed General','fixed-bespoke':'Adapton · Fixed Bespoke'}
scope_files = [f'../032/scope-{w}-time.json' for w in (1,8)]
scope_rows = [row for f in scope_files for row in json.loads((root.parent/f).read_text())]
for i,plot in enumerate(browser_scope.reduce_runs(scope_rows,systems=scope_methods)):
    plot['label'] = plot['label'].replace(' · scope · ',' · fixed scope · ')
    plot['file'] = scope_files[i%2]
    plots.append(plot)
top,archive=s.split('<h2 id="abstract">')
archive='<h2 id="abstract">'+archive
archive,tail=archive.split('</main>')
for k in ['abstract','intro','methods','results','discussion','related','conclusion','reproduce']:
    archive=archive.replace('id="'+k+'"','id="earlier-'+k+'"').replace('href="#'+k+'"','href="#earlier-'+k+'"')
archive=archive.replace('<h2 id="earlier-results">Results','<h2 id="earlier-results">Earlier comparisons').replace('Appendix · Reading the clients','Reading the clients')
top=top.replace('22 December','23 December').replace('<a href="#code">Listings','<a href="#earlier">Earlier Results')
js=(root/'compare.js').read_text().replace('DATASET',json.dumps(plots,separators=(',',':')))
(root.parent/'index.html').write_text(top+brief+archive+'</div></details></main>'+tail.replace('</body>','').replace('</html>','')+'\n<script>\n'+js+'\n</script>\n</html>\n')
