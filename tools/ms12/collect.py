"""Freeze the input data from local checkouts at their recorded revisions."""
from pathlib import Path
import json, re, subprocess, sys
here=Path(__file__).resolve().parent
ports=Path(sys.argv[1])
sources={}
for key in ('ml','hs','py','ts','rkt','ex','jl','scala','mo','swift','lean','rs','fumola'):
    root=ports/key if key!='fumola' else Path(sys.argv[2])
    repo='adapton-'+key if key!='fumola' else 'Fumola'
    rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    prefix=f'https://github.com/Adapton/{repo}/blob/{rev}/'
    def read(path):
        return subprocess.check_output(['git','show','HEAD:'+path],cwd=root,text=True)
    if key not in ('rs','fumola'):
        path='bench/samples.csv'
        sources[key]=prefix+path
        (here/'raw'/f'{key}.csv').write_text(read(path))
        continue
    # Published SVGs have rounded tooltip text. Read the line geometry at
    # the two endpoints against the labeled axes to recover approximate costs.
    panels=[]
    for index in (range(2,10) if key=='rs' else (2,3,6,7)):
        path=f'docs/report{94 if key=="rs" else 92}/figure-{index}.svg'
        svg=read(path)
        k,size=re.search(r'K = (\d+), ([\d,]+) elements',svg).groups()
        limit,unit=re.search('y="124.0" text-anchor="end">([.0-9]+) (ms|s)<',svg).groups()
        scale=float(limit)*(1000 if unit=='s' else 1)/400
        colors=['#c2410c','#a16207','#bcd4f6','#8db5ee','#5f95e3','#3874d6','#1f55b8','#173a80']
        lines=re.findall('<polyline points="([^"]+)" fill="none" stroke="([^"]+)"',svg)
        assert [color for _,color in lines]==colors
        endpoints=[]
        for points,_ in lines:
            xy=[tuple(map(float,p.split(','))) for p in points.split()]
            assert [x for x,y in xy]==[80+87.5*i for i in range(9)]
            costs=[(520-y)*scale for x,y in xy]
            assert max(abs(t-costs[0]-i*(costs[-1]-costs[0])/8) for i,t in enumerate(costs))<.11*scale
            endpoints.append([round(costs[0],6),round(costs[-1],6)])
        panels.append(dict(label=f'{size} · K{k}',url=prefix+path,endpoints=endpoints))
    sources[key]=panels
(here/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
