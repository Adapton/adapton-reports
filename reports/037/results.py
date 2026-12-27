"""Verify cross-run pairing and build the scope tables and chart."""
from statistics import median
import json
from pathlib import Path
def expand(doc,table):
    ci=json.loads(Path('ci-scope.json').read_text())
    hazel=json.loads(Path('defscope.json').read_text())
    reps=json.loads(Path('rotated.json').read_text())
    assert len(ci)==len(hazel)==18 and len(reps)==3
    for run in [hazel]+reps:
        assert len(run)==18
        for a,b in zip(ci,run):
            assert all(a[k]==b[k] for k in ['slots','width','seed','chunks','omitted'])
    sizes=[]; costs=[]; ds=[]; effects=[]; points=[]
    for i in range(0,18,3):
        row=ci[i]
        n=row['slots']
        w=row['width']
        label=f'{n//1000}k / {w}'
        if w==1:
            sizes.append([f'{n:,}',*[f"{x['binders']:,}" for x in ci[i:i+3]],row['chunks']])
        def med(arm,k,source=ci):
            return median(x['clients'][arm][k] for x in source[i:i+3])
        def pair(arm):
            return f"{med(arm,'total'):.1f} / {med(arm,'repair'):.1f}"
        costs.append([label,*map(pair,['fresh','general','standing-general','bespoke','standing-bespoke'])])
        ds.append([label,*[f"{med('defstatics',k,hazel):,.1f}" for k in ['start','median','median_items']]])
        def change(a,k):
            ratios=[r['clients']['standing-'+a][k]/r['clients'][a][k] for run in reps for r in run[i:i+3]]
            return 100*(median(ratios)-1)
        vals=[change(a,k) for a in ['general','bespoke'] for k in ['total','repair']]
        points.append((label,vals))
        effects.append([label,*[f'{v:+.1f}%' for v in vals]])
    def plot(offset,title):
        span=max(1,max(abs(v[offset+j]) for _,v in points for j in [0,1]))
        svg=[f'<svg viewBox="0 0 470 300" role="img" aria-label="{title}"><text x="10" y="23" font-weight="bold">{title}</text><path d="M270 43V262" stroke="currentColor"/>']
        for i,(name,v) in enumerate(points):
            y=54+36*i
            svg.append(f'<text x="8" y="{y+10}">{name}</text>')
            for j,color in enumerate(['#21978b','#d8843c']):
                x=v[offset+j]*125/span
                start=270+min(x,0)
                anchor='end' if x<0 else 'start'
                pos=270+x+(-4 if x<0 else 4)
                svg.append(f'<rect x="{start}" y="{y-7+j*14}" width="{abs(x)}" height="10" fill="{color}"/><text x="{pos}" y="{y+2+j*14}" text-anchor="{anchor}">{v[offset+j]:+.1f}%</text>')
        return ''.join(svg)+'<text x="260" y="284">0%</text></svg>'
    charts='<div class="charts">'+plot(0,'General')+plot(2,'Bespoke')+'</div>'
    return (doc.replace('@@SIZES@@',table(['Slots','Binders 17','Binders 42','Binders 73','Chunks'],sizes))
            .replace('@@COSTS@@',table(['Slots / names','Fresh','General','Standing G','Bespoke','Standing B'],costs))
            .replace('@@DEFTABLE@@',table(['Slots / names','Initial ms','Typical repair ms','Items analyzed per repair'],ds))
            .replace('@@EFFECTS@@',table(['Slots / names','General full','General repair','Bespoke full','Bespoke repair'],effects))
            .replace('@@CHARTS@@',charts))
