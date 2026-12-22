"""Validate a trace operation replay and rebuild its results table."""
import json
from pathlib import Path
from statistics import median
import sys

base=Path(__file__).resolve().parent
args=sys.argv[1:]
separate=args[:1]==['--separate']
if separate: args=args[1:]
study='separate' if separate else 'direct'
archive=base/(study+'.jsonl')
clients=['separate','unrolled','packed','direct'] if separate else ['bound','separate','packed','direct']
cases=[(n,s) for n in (128,512) for s in 'AB']
seeds=range(12345,12348)
records={}
sizes={}
for path in map(Path,args or [archive]):
    raw=path.read_text().splitlines()
    if args:
        lines=[json.loads(x.split('LINK ',1)[1]) for x in raw if 'LINK [' in x]
        side,={x[1] for x in lines}
        for line in raw:
            if 'SIZE ' in line:
                c,src,exe=line.split('SIZE ',1)[1].split()
                lines.append(['size',side,c,int(src),int(exe)])
    else:
        lines=list(map(json.loads,raw))
    for line in lines:
        if line[0]=='size':
            _,side,c,src,exe=line
            assert (side,c) not in sizes and min(src,exe)>0
            sizes[side,c]=(src,exe)
            continue
        n,s,k,c,r,v=line
        key=n,s,k,c,r
        assert key not in records
        if r==-1:
            assert len(v)==33 and all(len(x)==10 and min(x)>=0 for x in v)
        else:
            assert len(v)==35 and min(v)>=0 and sum(v[:2])<=v[2] and v[2:]==sorted(v[2:])
        records[key]=v
assert set(records)=={(n,s,k,c,r) for n,s in cases for k in seeds for c in clients for r in range(-1,12)}
assert set(sizes)=={(s,c) for s in 'AB' for c in clients}
print('Source and binary sizes',sizes)
rows=[]
def times(v):
    return v[2],v[-1]-v[2],v[-1]
def med(rows):
    return list(map(median,zip(*rows)))
for n,s in cases:
    for c in clients:
        for k in seeds:
            ref=records[n,s,k,clients[0],-1]
            cur=records[n,s,k,c,-1]
            assert all(x[:4]+x[5:]==y[:4]+y[5:] for x,y in zip(ref,cur))
    for metric,label in enumerate(['Opening','Repairs','Session']):
        samples={c:[median(times(records[n,s,k,c,r])[metric] for r in range(12)) for k in seeds] for c in clients}
        cells=[f'{n} · {s}',label,*[f'{median(samples[c])/1e6:.3f}' for c in clients]]
        print(*cells)
        rows.append('<tr>'+''.join(f'<td>{x}</td>' for x in cells)+'</tr>')
comparisons=([('unrolled','separate'),('direct','packed'),('unrolled','direct'),('separate','packed'),('separate','direct')]
             if separate else [('direct',c) for c in clients[:-1]])
for test,c in comparisons:
    pairs=[]
    for n,s in cases:
        for k in seeds:
            a,b=[med(times(records[n,s,k,d,r]) for r in range(12)) for d in [c,test]]
            pairs.append([100*(1-y/x) for x,y in zip(a,b)])
    print(test,'vs',c,'wins', [sum(x>0 for x in col) for col in zip(*pairs)],'median % saved',med(pairs))
    diffs=sorted({x[4]-y[4] for n,s in cases for k in seeds
        for x,y in zip(records[n,s,k,test,-1],records[n,s,k,c,-1])})
    print('Allocation differences (bytes)',diffs if len(diffs)<10 else (min(diffs),max(diffs)))
if args:
    lines=[['size',*key,*v] for key,v in sorted(sizes.items())]+[[*key,v] for key,v in sorted(records.items())]
    archive.write_text(''.join(json.dumps(row,separators=(',',':'))+'\n' for row in lines))
page=base.parent/'index.html'
start,end=f'<!-- {study} -->',f'<!-- /{study} -->'
first,rest=page.read_text().split(start)
_,last=rest.split(end)
page.write_text(first+start+'\n'+'\n'.join(rows)+'\n'+end+last)
