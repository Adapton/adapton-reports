"""Validate the three modes and produce one line per seed and client."""
import csv,collections,statistics
from statistics import median
from pathlib import Path

def rows(name):
 with open(name+'.csv') as f:yield from csv.reader(f)
def key(r):return tuple(r[:5])
cost={key(r):list(map(int,r[5:])) for r in rows('repair-counts')}
probe={key(r):list(map(int,r[5:])) for r in rows('probes')}
assert cost.keys()==probe.keys() and len(cost)==3*3*4*3*128
times=collections.defaultdict(list)
for *k,r,t in rows('repair-time'):times[tuple(k)].append(int(t))
for l in ('0','2','4','6'):
 h=collections.defaultdict(collections.Counter)
 for r in rows('arc-'+l):
  if r[9]!='Here' or r[7] in ('force','miss'):h[key(r)][r[7]]+=1
 assert len(h)==9
 for k,c in h.items():
  v=cost[k];p=probe[k]
  if c['signal']!=v[2]+v[3]: print('delta',k,c['signal']-v[2]-v[3])
  assert [c['align'],c['reuse'],c['rerun'],c['miss'],c['force']+c['miss']]==[v[4],v[7],v[8],v[9],v[5]+p[1]],(k,c,v,p)
for r in rows('iterator'):
 if r[6]!='0' or r[5] not in ('tree','flat'):continue
 k=(r[0],r[2],r[4],r[5])
 values=[cost[k+(str(i),)] for i in range(1,129)]
 assert [sum(x[5] for x in values),sum(x[2]+x[3] for x in values),sum(x[8] for x in values),sum(x[6] for x in values)]==list(map(int,r[14:18]))
fields='seed case level client us changed editSignals demandSignals alignedEdges forces checks alignedRepairs reevaluations misses reuses gets puts editReaders demandReaders dirtyScan repairForces repairWalk championVisits filterVisits expanded emitted'.split()
summary=collections.defaultdict(list)
with open('repair-summary.csv','w') as f:
 out=csv.writer(f,lineterminator='\n');out.writerow(fields)
 for k,ts in sorted(times.items()):
  assert len(ts)==9
  keys=[k+(str(i),) for i in range(1,129)]
  v=[median(ts)]+[sum(col) for col in zip(*(cost[j][1:]+probe[j] for j in keys))]
  assert len(v)==len(fields)-4
  out.writerow([*k,*v]);summary[k[1:]].append(v)
assert len(summary)==36
for k,vs in sorted(summary.items()):
 assert len(vs)==3
 print(*k,*[median(col) for col in zip(*vs)])
with open('edit-samples.csv','w') as f:
 out=csv.writer(f,lineterminator='\n');out.writerow(fields[:4]+['edit','x']+fields[5:])
 for k in sorted(cost):
  if k[0]=='12345' and k[1]=='arc' and int(k[4])<=3:out.writerow([*k,*cost[k],*probe[k]])
