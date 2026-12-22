from collect import validate,root
from statistics import median
import json
reports=root.parents[1]
def read(p):return json.loads(p.read_text())
def lead(a,b):
    i=1+max((i for i,(x,y) in enumerate(zip(a,b)) if x>=y),default=-1)
    return i if i<=128 else '—'

def reference(d,n,w,c):
    if d=='reach':return '—'
    if d=='reverse':
        r,=[r for r in read(reports/'022/study/reverse.json') if r[:2]==[f'{n//1000}K',10]]
        return f'{r[-1]} / {r[5]}'
    if d=='rust':
        rows=read(reports/f'027/ports/scope-{c}{w}.json')
        r,=[r for r in rows if r['n']==n and r['k']==9]
        f=r['b']
    else:
        rows=read(reports/('026/multi.json' if w==8 else '026/results.json'))
        r,=[r for r in rows if r['n']==n and r['k']==9 and r['client']==c and r.get('w',1)==w]
        f=r['f']
    assert lead(r['a'],f)==r['cross']
    return f"{f[-1]/r['a'][-1]:.2f}× / {r['cross']}"

def cases():
    for d in ['original','rust','reach','reverse']:
        for w in ([0] if d=='reverse' else [8] if d=='reach' else [8,1]):
            for n in ([100000] if d=='reach' else [10000,50000,100000] if d=='original' else [10000,50000]):
                yield d,n,w

def summarize(d,n,w):
    k=f'{d}-{n}-{w}'
    samples=read(root/(k+'.json'))
    seeds,clients=validate(k,samples)
    unit=1000000 if d=='rust' else 1000
    curves={}
    repairs={}
    for c in clients:
        runs=[[samples[f'{s}/{i}/{c}'] for i in range(len(clients))] for s in seeds]
        series=[list(map(median,zip(*g))) for g in runs]
        curves[c]=[v/unit for v in map(median,zip(*series))]
        repairs[c]=median(b-a for g in runs for r in g for a,b in zip(r,r[1:]))*1000/unit
    label=('Rust' if d=='rust' else 'OCaml')+' · '+('Reversal' if not w else f'{w} name'+('s' if w>1 else ''))+f' · {n//1000}K'+(' · targeted' if d=='reach' else '')
    return dict(key=k,label=label,peer='Salsa' if d=='rust' else 'Incremental',curves=curves,repairs=repairs)

if __name__=='__main__':
    for d,n,w in cases():
        if not (root/f'{d}-{n}-{w}.json').exists():continue
        r=summarize(d,n,w)
        x=r['curves']
        print(r['label'],[(k,round(a[0],3),round(a[-1],3),round(x['fresh'][-1]/a[-1],2),lead(a,x['fresh']),round(x['peer'][-1]/a[-1],2)) for k,a in x.items()])
