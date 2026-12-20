"""Summarize matched strip experiments. No history in either performance mode."""
import csv
from pathlib import Path
from statistics import median as med
from collections import defaultdict
def read(s):
 with Path(__file__).with_name('cut-'+s+'.csv').open() as f: return list(csv.reader(f))
t=defaultdict(list)
for k,seed,rep,kind,name,*row in read('time'):
 c=list(map(int,row))
 assert len(c)==129 and c==sorted(c)
 t[k,kind,name,seed].append(c)
counts={(k,kind,name,seed,int(i)):list(map(int,row))for k,seed,rep,kind,name,i,*row in read('count')}
sched={(k,kind,seed,int(i)):(axis,*map(int,row))for k,seed,kind,i,axis,*row in read('schedule')}
assert len(counts)==3096 and len(sched)==768 and len(t)==24
assert all(len(v)==6 for v in t.values())
seeds=['12345','12346','12347']
names=['absolute_coord','relative_coord']
for seed in seeds:
 assert len({sched['8','inside',seed,i][:2] for i in range(64)})==64
 for i in range(64):
  a,b=[sched[k,'inside',seed,i]for k in ['8','9']]
  assert a[:3]==b[:3] and min(a[3],b[3])>0
for k in ['8','9']:
 for kind in ['mid','inside']:
  ns=[sched[k,kind,s,i][3]for s in seeds for i in range(64)]
  print(k,kind,'straddling',min(ns),med(ns),max(ns))
  for name in names:
   def timing(fn):return med(med(fn(c) for c in t[k,kind,name,s])for s in seeds)
   def avg(c,p):return sum(c[i]-c[i-1]for i in range(p,129,2))/64
   print(name,'startup, open, close, pooled, total (µs)',*[round(timing(fn),3)for fn in (lambda c:c[0],lambda c:avg(c,1),lambda c:avg(c,2),lambda c:(c[-1]-c[0])/128,lambda c:c[-1])])
   edits=[counts[k,kind,name,s,i]for s in seeds for i in range(1,129)]
   print('median/max',[(med(col),max(col))for col in zip(*edits)])
  if kind=='inside':
   for lo,hi in [(0,10001),(0,2500),(2500,5000),(5000,7500),(7500,10001)]:
    pairs=[]
    for s in seeds:
     for j in range(64):
      if lo<=sched[k,kind,s,j][-1]<hi:
       pairs.append([med(c[2*j+2]-c[2*j] for c in t[k,kind,name,s])for name in names])
    print(lo,len(pairs),sum(a>b for a,b in pairs),sum(a==b for a,b in pairs),[med(col)for col in zip(*pairs)])
# One row per matched position, with paired time from consecutive demands.
import json
data={}
for k in ['8','9']:
 rows=[]
 for s in seeds:
  for j in range(64):
   pair=[med(c[2*j+2]-c[2*j] for c in t[k,'inside',name,s])for name in names]
   assert min(pair)>0
   rows.append([int(s),j,*sched[k,'inside',s,j],*pair])
 data[k]=rows
 print(k,'ratio range',min(r[-2]/r[-1]for r in rows),max(r[-2]/r[-1]for r in rows))
Path(__file__).with_name('cut-pairs.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
