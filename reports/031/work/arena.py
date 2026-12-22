"""Rebuild the inline edge table from the two matrix jobs."""
import json, sys
from pathlib import Path
from statistics import mean, median

base=Path(__file__).resolve().parent
archive=base/'arena.jsonl'
clients=['bound','separate','packed']
cases=[(n,s) for n in (128,512) for s in 'AB']
seeds=range(12345,12348)
data={}
for path in map(Path,sys.argv[1:] or [archive]):
    for line in path.read_text().splitlines():
        if sys.argv[1:]:
            if 'LINK [' not in line: continue
            line=line.split('LINK ',1)[1]
        n,s,k,c,r,v=json.loads(line)
        key=n,s,k,c,r
        assert key not in data
        if r==-1:
            assert len(v)==33 and all(len(x)==10 and min(x)>=0 for x in v)
        else:
            assert len(v)==35 and min(v)>=0 and sum(v[:2])<=v[2] and v[2:]==sorted(v[2:])
        data[key]=v
assert set(data)=={(n,s,k,c,r) for n,s in cases for k in seeds for c in clients for r in range(-1,12)}
def times(v):
    return v[2],v[-1]-v[2],v[-1]
def med(rows):
    return list(map(median,zip(*rows)))
rows=[]
pairs=[('packed','separate'),('packed','bound'),('separate','bound')]
wins={p:[0,0,0] for p in pairs}
for n,s in cases:
    by_client={}
    for c in clients:
        work=[data[n,s,k,c,-1] for k in seeds]
        for k,seq in zip(seeds,work):
            assert all(x[:4]+x[5:]==y[:4]+y[5:] for x,y in zip(seq,data[n,s,k,'bound',-1]))
        opening=mean(seq[0][4] for seq in work)
        edit=mean(x[4] for seq in work for x in seq[1:])
        samples=by_client[c]=[med(times(data[n,s,k,c,r]) for r in range(12)) for k in seeds]
        cells=[f'{n} · {s}',c.title(),f'{opening/1e6:.3f}',f'{edit/1000:.1f}',
               *[f'{x/1e6:.3f}' for x in med(samples)]]
        print(*cells)
        rows.append('<tr>'+''.join(f'<td>{x}</td>' for x in cells)+'</tr>')
    for k in seeds:
        old,new=[data[n,s,k,c,-1] for c in ('separate','packed')]
        print('Diagnostic',n,s,k,'opening saved',old[0][4]-new[0][4],
              'edges',old[0][2],'per edit savings',sorted({x[4]-y[4] for x,y in zip(old[1:],new[1:])}))
    for a,b in pairs:
        for x,y in zip(by_client[a],by_client[b]):
            for i in range(3):
                wins[a,b][i]+=int(x[i]<y[i])
print('Paired wins (opening, repairs, total)',wins)
if sys.argv[1:]:
    archive.write_text(''.join(json.dumps([*key,v],separators=(',',':'))+'\n' for key,v in sorted(data.items())))
page=base.parent/'index.html'
first,rest=page.read_text().split('<!-- arena -->')
_,last=rest.split('<!-- /arena -->')
page.write_text(first+'<!-- arena -->\n'+'\n'.join(rows)+'\n<!-- /arena -->'+last)
