"""Rebuild axis.json from plain or compressed measurement files."""
import csv,gzip,json
from pathlib import Path
from statistics import median
from collections import defaultdict
root=Path(__file__).parent
def rows(name):
 path=root/f'axis-{name}.csv'
 with (path.open() if path.exists() else gzip.open(str(path)+'.gz','rt')) as f:
  yield from csv.reader(f)
peaks=[5,9,17,33,65,129,257,513,1025]
seeds=['12345','12346','12347']
variants=['absolute_coord','relative_coord']
ops=['build']+['open','add','remove','close','add','remove']*64
groups={'total':range(385),'build':[0],'strip':[],'point':[],'open':[],'close':[],'add':[],'remove':[]}
for i,op in enumerate(ops[1:],1):
 groups[op].append(i)
 groups['strip' if op in ('open','close') else 'point'].append(i)
times=defaultdict(dict)
counts=defaultdict(dict)
for p,k,s,r,v,*curve in rows('time'):
 c=list(map(int,curve))
 assert len(c)==385 and sorted(c)==c and r not in times[p,k,s,v]
 times[p,k,s,v][r]=[c[0]]+[y-x for x,y in zip(c,c[1:])]
for p,k,s,r,v,i,op,*vals in rows('count'):
 i=int(i)
 assert r=='1' and ops[i]==op and len(vals)==7 and i not in counts[p,k,s,v]
 counts[p,k,s,v][i]=list(map(int,vals))
local=set()
chunks=defaultdict(list)
for p,k,s,r,v,i,encoded,branches,probes,n,size,mx in rows('local'):
 key=p,k,s,v
 i=int(i)
 assert r=='1' and (key,i) not in local and len(counts[key][i])==7
 assert int(size)==int(p)-1+(i%6 in (1,2,3))
 local.add((key,i))
 chunks[p].append((int(size),int(n),int(mx)))
 counts[key][i].extend([int(encoded),int(branches)+int(probes),int(branches),int(probes)])
assert len(local)==108*385
for p,a in chunks.items():
 print('chunks',p,round(sum(x for x,y,z in a)/sum(y for x,y,z in a),2),max(z for x,y,z in a))
for name in ('count','local'):
 with gzip.open(root/f'sweep-{name}.csv.gz','rt') as f:
  old=list(csv.reader(f))
 assert len(old)==len(local)
 for p,k,s,r,v,i,*vals in old:
  cur=counts[p,k,s,v][int(i)]
  if name=='count':assert list(map(int,vals[1:]))==cur[:7]
  else:assert int(vals[0])==cur[7]
assert len(times)==len(counts)==108
out={}
for k in ['8','9']:
 out[k]={}
 for n in peaks:
  p=str(n)
  pair=out[k][p]={}
  for v in variants:
   d=pair[v]={}
   keys=[(p,k,s,v) for s in seeds]
   assert all(len(times[key])==6 and len(counts[key])==385 for key in keys)
   for name,idx in groups.items():
    scale=1000 if name in ('total','build') else len(idx)
    byseed=[median(sum(c[i] for i in idx)/scale for c in times[key].values()) for key in keys]
    if name=='total':
     cols=zip(*[[sum(counts[key][i][j] for i in idx) for j in range(11)] for key in keys])
    else:
     cols=zip(*(counts[key][i] for key in keys for i in idx))
    d[name]=[round(median(byseed),4),[[median(col),max(col)] for col in cols],byseed]
  a,b=pair.values()
  print(k,p,*[round(x['total'][0],2) for x in (a,b)],round(a['total'][0]/b['total'][0],2),
        'min ratio',round(min(x/y for x,y in zip(a['total'][2],b['total'][2])),2))
  if n in (5,1025):
   for g in ('strip','point'):
    for x in (a,b):print(g,*x[g][:2])
checks=list(rows('check'))
assert len(checks)==108 and {(p,k,s,v) for p,k,s,r,v,m in checks if m=='385' and r=='1'}==set(times)
(root/'axis.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
