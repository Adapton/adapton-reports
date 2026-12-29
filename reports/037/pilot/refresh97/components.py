"""Render the isolated item study. One unit per chart, independent sessions per series."""
from pathlib import Path
import json
from math import log10, log2
from statistics import median

sizes = (50,200,800,1600,6400)


def load(root, n, mode, label):
    record = json.loads((root/f'chain1285-{mode}-{n}-{label}/rows.jsonl').read_text())
    d = record['data']
    assert d['n']==n and d['audit']['count']==2*n+4 and d['copies']==2
    assert d['audit']['fullCopies']==3*n+22 and len(d['timings'])==8
    if mode!='view':
        assert d['batch']==200 and d['seq']==8200
    return d


def rows(root):
    for n in sizes:
        view = load(root,n,'view','stable')
        points = [median(t[k] for t in view['timings']) for k in ('point','parent','material')]
        profiles = [[load(root,n,m,t) for t in ('a','b')] for m in ('prof','cache')]
        assert len({s['checksum'] for pair in profiles for s in pair})==1
        assert all(s['audit']==view['audit'] for pair in profiles for s in pair)
        costs = [[1000*median(r['point'] for r in s['timings']) for s in pair] for pair in profiles]
        yield n,points,costs


def plot(root,dest):
    samples=list(rows(root))
    out=['<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="t d" viewBox="0 0 640 670">',
         '<title id="t">One literal edit inside a helper</title>',
         '<desc id="d">Log scales. Returning the entire result costs more as depth grows. The scope cache reduces the cost of repeated point queries. See the table for both runs.</desc>',
         '<rect width="640" height="670" rx="10" fill="#fbfaf5"/>',
         '<g fill="#183845" font-family="system-ui,sans-serif" font-size="16">']
    def text(x,y,s,anchor='start',attrs=''):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" {attrs}>{s}</text>')
    def x(n):return 80+492*log2(n/50)/7
    for panel,(title,ticks,series) in enumerate([
            ('Edit and deliver a result · ms',[.03,.1,.3,1,3,10],
             [('Point','#007565',0),('Outermost let','#2c5aae',1),('Map + elaboration','#b6471f',2)]),
            ('Edit and read one expression · µs',[8,20,50,100,200,500],
             [('Scope search','#b6471f',0),('Cached search','#007565',1)])]):
        top=panel*330
        def y(v):
            return top+270-180*log10(v/ticks[0])/log10(ticks[-1]/ticks[0])
        text(21,top+31,title,attrs='font-size="21" font-weight="700"')
        for t in ticks:
            out.append(f'<path d="M80 {y(t)}H585" stroke="#cbd9d5"/>')
            text(68,y(t)+5,t,'end')
        for n in sizes:
            text(x(n),top+298,f'{n:,}','middle')
        text(330,top+323,'Local bindings · logarithmic axes','middle')
        for name,color,j in series:
            key=45+j*(220 if panel else 175)
            out.append(f'<path d="M{key} {top+59}h24" stroke="{color}" stroke-width="4"/>')
            text(key+31,top+64,name)
            pts=[(n,median(c[j]) if panel else p[j]) for n,p,c in samples]
            coords=' '.join(f'{x(n):.2f},{y(t):.2f}' for n,t in pts)
            out.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="3" fill="none"/>')
            for n,t in pts:
                out.append(f'<circle cx="{x(n)}" cy="{y(t)}" r="5" fill="{color}"><title>{name}, {n} lets, {t:.4f}</title></circle>')
    out.append('</g></svg>')
    dest.write_text('\n'.join(out)+'\n')
    return samples
