"""Validate the paired matched-put run and regenerate its table."""
from pathlib import Path
from statistics import median, mean
import json, sys

base = Path(__file__).resolve().parent
archive = base/'puts.jsonl'
cases = [(n,s) for n in (128,512) for s in 'AB']
clients = ('bound','fixed')
seeds = range(12345,12348)
reps = range(10,20)
data = {}
for file in map(Path,sys.argv[1:] or [archive]):
    for line in file.read_text().splitlines():
        if sys.argv[1:]:
            if 'LINK [' not in line: continue
            line = line.split('LINK ',1)[1]
        n,s,k,c,r,v = json.loads(line)
        if c not in clients or 0<=r<10: continue
        key = n,s,k,c,r
        assert key not in data
        if r==-1:
            assert len(v)==33 and all(len(x)==(7 if c=='fixed' else 5) and min(x)>=0 for x in v)
        else:
            assert len(v)==35 and v[2:]==sorted(v[2:]) and sum(v[:2])<=v[2] and min(v)>=0
        data[key]=v
assert set(data)=={(n,s,k,c,r) for n,s in cases for k in seeds for c in clients for r in [-1,*reps]}
rows=[]
wins=[0]*3
for n,s in cases:
    work=[]
    for k in seeds:
        a,b=[data[n,s,k,c,-1] for c in clients]
        assert b[0][5]==0 and b[0][6]>0
        assert all(x[:4]==y[:4] for x,y in zip(a,b))
        assert b[0][4]-a[0][4]==144*b[0][6]
        print(n,s,k,'net bytes',sum(y[4]-x[4] for x,y in zip(a,b)))
        for x,y in zip(a[1:],b[1:]):
            assert y[5]>0 and y[6]==0
            assert x[4]-y[4]==104*y[5]
            work.append((y[5],x[4],y[4]))
    count,old,new=map(mean,zip(*work))
    def times(v): return v[2],v[-1]-v[2],v[-1]
    def per_seed(k,c):
        return list(map(median,zip(*(times(data[n,s,k,c,r]) for r in reps))))
    a,b=[[per_seed(k,c) for k in seeds] for c in clients]
    for x,y in zip(a,b):
        print(n,s, 'fixed minus bound (ms)',*[round((j-i)/1e6,4) for i,j in zip(x,y)])
        for t in range(3): wins[t]+=int(y[t]<x[t])
    med=lambda samples:[median(z)/1e6 for z in zip(*samples)]
    row=[f'{n} · {s}',f'{count:.1f}',f'{old/1000:.1f} → {new/1000:.1f}']
    row += [f'{i:.3f} → {j:.3f}' for i,j in zip(med(a),med(b))]
    print(*row)
    rows.append('<tr>'+''.join(f'<td>{z}</td>' for z in row)+'</tr>')
print('Fixed wins (opening, repairs, session)',wins)
if sys.argv[1:]:
    archive.write_text(''.join(json.dumps([*key,v],separators=(',',':'))+'\n' for key,v in sorted(data.items())))
page=base.parent/'index.html'
first,rest=page.read_text().split('<!-- puts -->')
_,last=rest.split('<!-- /puts -->')
page.write_text(first+'<!-- puts -->\n'+'\n'.join(rows)+'\n<!-- /puts -->'+last)
