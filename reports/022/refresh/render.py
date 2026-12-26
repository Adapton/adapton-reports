"""Run after run.py. Pass the raw directory once to package completed grids."""
from comparison import comparison
import base64,json,sys,zlib
from pathlib import Path
from statistics import median
from collections import defaultdict

root=Path(__file__).resolve().parent
blob=root/'samples.zlib.b64'
if len(sys.argv)>1:
    data=[json.loads(f.read_text()) for f in sorted(Path(sys.argv[1]).glob('*.json'))]
    blob.write_bytes(base64.encodebytes(zlib.compress(json.dumps(data,separators=(',',':')).encode(),9)))
data=json.loads(zlib.decompress(base64.b64decode(blob.read_bytes())))
def med(rows):return list(map(median,zip(*rows,strict=True)))
def curve(group):
    return med([med(a) for a in group.values()])
def measure(a,b):
    assert len(a)==len(b)
    first=next((i for i,(x,y) in enumerate(zip(a,b)) if x<y),'—')
    sustained=1+max((i for i,(x,y) in enumerate(zip(a,b)) if x>=y),default=-1)
    return first,sustained if sustained<len(a) else '—'
def ref(lang,t,n):
    if t.startswith('sort'):return 'demand-'+lang+'-'+t[4:]
    if t.startswith(('general','bespoke')):return ('original' if lang=='ml' else 'rust')+f'-{n}-{t[-1]}'
    if t.startswith('matrix'):return f'matrix-{n}-{t[-1]}'
    if t.startswith('quad'):return f'quad-{n}-{t[4:]}'
    if t=='reverse':return f'reverse-{n}-0'
    return f'quickhull-{n}-{t}-pivot'
labels={'reverse':'Reversal','disk':'QuickHull · disk','gaussian':'QuickHull · Gaussian','matrixA':'Matrix · A','matrixB':'Matrix · B','quadclustered':'Quadtree · clustered','quaduniform':'Quadtree · uniform'}
for v in ['general','bespoke']:
    for w in [1,8]:labels[v+str(w)]=f'Scope · {v.title()} · {w}'
for d in ['first','10','25','50','100']:labels['sort'+d]='Sort · '+('first chunk' if d=='first' else d+'%')
groups=defaultdict(list)
for l,t,n,s,a in data:groups[l,t,n].append((s,a))
# Original sustained leads as recorded by the grading studies in benchmarks.json.
original={
 'sortfirst':[1],'sort10':[4],'sort25':[4],'sort50':[5],'sort100':[4],
 'general1':[3,1,1],'general8':[2,2,2],'bespoke1':[1,1,1],'bespoke8':[2,2,1],
 'reverse':[1,2],'disk':[1,1],'gaussian':[1,1],
 'matrixA':[1],'matrixB':[1],'quaduniform':[1],'quadclustered':[0]}
def registered(l,t,n):
    if l=='rs':return {'sortfirst':8,'sort10':19}.get(t,'·')
    if t.startswith('quad') and n!=1000000 or t.startswith('matrix') and n!=512:return '·'
    return original[t][[10000,50000,100000].index(n) if len(original[t])>1 else 0]
rows=[];changes=[]
for (l,t,n),traces in sorted(groups.items()):
    assert len(traces)==3, (l,t,n)
    g=defaultdict(lambda:defaultdict(list))
    for s,runs in traces:
        for c,i,a in runs:g[c][s].append(a)
    v,=set(g)-{'fresh'}
    assert all(len(m)==3 and all(len(a)==3 for a in m.values()) for m in g.values())
    file=ref(l,t,n)
    old=json.loads((root.parents[1]/'030/polished'/(file+'.json')).read_text())
    old=old.get('times',old)
    o=defaultdict(lambda:defaultdict(list))
    for key,a in old.items():
        s,r,c=key.split('/')
        if int(s) in g[v]:o[c][int(s)].append(a)
    assert set(o[v])==set(o['fresh'])==set(g[v])
    a,b=map(curve,[g[v],g['fresh']])
    first,new=measure(a,b)
    _,then=measure(curve(o[v]),curve(o['fresh']))
    change=then!=new
    if change:changes.append((l,t,n,then,new))
    label=('OCaml' if l=='ml' else 'Rust')+' · '+labels[t]
    rows.append(f'<tr><th>{label}</th><td>{n:,}</td><td>{len(a)-1}</td><td>{registered(l,t,n)}</td><td><a href="../030/polished/{file}.json">{then}</a></td><td>{first}</td><td>'+ (f'<strong>{new}</strong>' if change else str(new))+f'</td><td>{a[0]/b[0]:.2f}×</td><td>{b[-1]/a[-1]:.2f}×</td></tr>')
assert len(rows)==43
print(len(rows),changes)
page=root.parent/'index.html'
before,after=page.read_text().split('<!-- replay -->')
page.write_text(before+'<!-- replay -->\n'+(root/'panel.html').read_text().replace('ROWS',comparison(rows)).replace('CHANGED',str(len(changes))).replace('TOTAL',str(len(rows)))+'<!-- end replay -->'+after.split('<!-- end replay -->')[1])
