"""Render the independent contrasts from raw session traces."""
from pathlib import Path
from collections import defaultdict
from statistics import median
import json
from itertools import takewhile
names=dict(sort10='mergeSort · 10%',sort100='mergeSort · full',general='Type checking · General',bespoke='Type checking · Bespoke',disk='QuickHull · disk',gaussian='QuickHull · Gaussian',quad='Quadtree',matrix='Dense matrix',reverse='Reversal')
def summary(rows):
    data=[]
    for seed,r in sorted(rows.items()):
        assert set(r)==set(range(-1,6))
        a,w,n,e=r[-1]
        times=[[x[0],x[-1]-x[0],x[-1]] for i,x in r.items() if i>=0]
        data.append([e,w*8,a,*map(median,zip(*times))])
    assert len(data)==3
    return list(map(median,zip(*data)))
details=[]
def panel(file,variant):
    d=defaultdict(lambda:defaultdict(lambda:defaultdict(dict)))
    for line in Path(file).read_text().splitlines():
        j,s,i,v,x=json.loads(line)
        assert i not in d[j][v][s]
        d[j][v][s][i]=x
    assert len(d)==(9 if variant=='combined' else 2)
    rows=''
    for j,vs in d.items():
        def profile(v):
            traces=list(vs[v].values())
            per_seed=[list(map(median,zip(*(r[i] for i in range(6))))) for r in traces]
            typical=median(median(median(b-a for a,b in zip(r[i],r[i][1:])) for i in range(6)) for r in traces)
            ends=[x[-1]/1000 for x in per_seed]
            return list(map(median,zip(*per_seed))), f'{typical:g}', f'{min(ends):.2f}–{max(ends):.2f}'
        x,xt,xr=profile('stock')
        y,yt,yr=profile(variant)
        assert len(x)==len(y)==(33 if j in ('disk','gaussian','matrix') else 129)
        wins=[b<a for a,b in zip(x,y)]
        first=wins.index(True) if any(wins) else 'none'
        sustained=len(wins)-sum(1 for _ in takewhile(bool,reversed(wins))) if wins[-1] else 'none'
        label='One edge' if variant=='combined' else 'Shared output'
        details.append(f'<tr><th>{names[j]}</th><td>{label}</td><td>{xt} → {yt}</td><td>{xr} → {yr}</td><td>{first}</td><td>{sustained}</td></tr>')
        a,b=[summary(vs[v]) for v in ['stock',variant]]
        rows+='<tr><th>'+names[j]+'</th>'
        for i,(x,y) in enumerate(zip(a,b)):
            rate=100*(y/x-1)
            label='≈0%' if abs(rate)<0.05 else f'{rate:+.1f}%'
            def fmt(t):
                return f'{t:,.0f}' if not i else f'{t/(1048576 if i<3 else 1000):.3f}'
            rows+=f'<td><b class="{"save" if rate<-.05 else "cost" if rate>.05 else ""}">{label}</b><small>{fmt(x)} → {fmt(y)}</small></td>'
        rows+='</tr>'
    return '<div class="scroll"><table><thead><tr><th>Client</th><th>Live edges</th><th>Live MiB</th><th>Allocated MiB</th><th>Opening ms</th><th>Repairs ms</th><th>Session ms</th></tr></thead><tbody>'+rows+'</tbody></table></div>'
def inputs():
    data=defaultdict(lambda:defaultdict(lambda:defaultdict(dict)))
    for line in Path('input.jsonl').read_text().splitlines():
        lang,demand,seed,rep,v,x=json.loads(line)
        r=data[lang,demand][v][seed]
        assert rep not in r
        if rep>=0:
            assert len(x)==129 and sorted(x)==x
        r[rep]=x
    def collect(seeds,n):
        assert sorted(seeds)==[12345,12346,12347]
        samples=[]
        curves=[]
        for r in seeds.values():
            assert set(r)==set(range(-1,n))
            runs=[r[i] for i in range(n)]
            curves.append(list(map(median,zip(*runs))))
            samples.append([r[-1],median(t[0] for t in runs),
                median(t[-1]-t[0] for t in runs),median(t[-1] for t in runs),
                median(median(b-a for a,b in zip(t,t[1:])) for t in runs)])
        ends=[r[3]/1e6 for r in samples]
        return list(map(median,zip(*samples))), list(map(median,zip(*curves))),f'{min(ends):.2f}–{max(ends):.2f}'
    rows=''
    for lang,d in [('Rust','first'),('Rust','10'),('OCaml','first'),('OCaml','10'),('OCaml','100')]:
        variants=data[lang,d]
        n=20 if lang=='Rust' else 6
        trial='spans' if lang=='Rust' else ('hoist' if d=='100' else 'overlay')
        a,x,xr=collect(variants['base'],n)
        b,y,yr=collect(variants[trial],n)
        title=lang+' · '+{'first':'first chunk','10':'10%','100':'full'}[d]
        rows+=f'<tr><th>{title}</th>'
        for i,(u,v) in enumerate(zip(a,b)):
            scale=[1048576,1e6,1e6,1e6,1000][i]
            rows+=f'<td><b class="{"save" if v<u else "cost"}">{100*(v/u-1):+.2f}%</b><small>{u/scale:.3f} → {v/scale:.3f}</small></td>'
        rows+='</tr>'
        wins=[v<u for u,v in zip(x,y)]
        first=wins.index(True) if any(wins) else 'none'
        sustained=1+max((i for i,w in enumerate(wins) if not w),default=-1) if wins[-1] else 'none'
        details.append(f'<tr><th>{title}</th><td>Edited input</td><td>{a[4]/1000:g} → {b[4]/1000:g}</td><td>{xr} → {yr}</td><td>{first}</td><td>{sustained}</td></tr>')
    return '<div class="scroll"><table><tr><th>mergeSort</th><th>Allocated MiB</th><th>Opening ms</th><th>Repairs ms</th><th>Session ms</th><th>Typical edit µs</th></tr>'+rows+'</table></div>'
page=Path('page.in').read_text().replace('@EDGES@',panel('edges.jsonl','combined')).replace('@ARRAYS@',panel('arrays.jsonl','share'))
page=page.replace('@INPUT@',inputs())
page=page.replace('@DETAIL@','<div class="scroll"><table><tr><th>Client</th><th>Trial</th><th>Edit µs</th><th>Session range ms</th><th>First</th><th>Sustained</th></tr>'+''.join(details)+'</table></div>')
Path('index.html').write_text(page)
