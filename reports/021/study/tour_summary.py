"""Validate the traces and summarize a matched scan/tournament comparison."""
from pathlib import Path
from statistics import median
import csv,json
def read(name):
 with open(name) as f:
  for w,s,k,r,*row in csv.reader(f):
   yield (w,int(s),int(k),int(r)),list(map(int,row))
counts=dict(read('tour-count.csv'))
clock=dict(read('tour-timed.csv'))
trace=dict(read('tour-timed.log'))
assert len(counts)==72 and len(clock)==len(trace)==576
for key,v in clock.items():
 assert len(trace[key])==128 and trace[key]==sorted(trace[key])
 assert abs(v[0]+v[1]-trace[key][-1])<=1
 assert v[2:4]==counts[key[:3]+(0,)][2:4]
for r in csv.DictReader(open('repair-summary.csv')):
 if r['client']=='tree' and r['level']=='2':
  v=counts[r['case'],int(r['seed']),-1,0]
  assert [v[i] for i in [4,5,7,8,9,10,12]]==[int(r[c]) for c in
    ['gets','forces','checks','reevaluations','misses','alignedRepairs','championVisits']]
  assert v[6]==int(r['editSignals'])+int(r['demandSignals'])
seeds=range(12345,12348)
out={}
for w in ['arc','small','jump']:
 out[w]={}
 for k in range(-1,7):
  versions=[]
  for s in seeds:
   key=(w,s,k)
   v=counts[key+(0,)]
   series=[[clock[key+(r,)][0]]+trace[key+(r,)] for r in range(1,9)]
   times=list(map(median,zip(*series)))
   edits=median(clock[key+(r,)][1] for r in range(1,9))
   versions.append([edits,v[15]/v[16],*v[2:],*times])
  agg=list(map(median,zip(*versions)))
  cost,avg,*rest=agg
  stats=rest[:-129];curve=rest[-129:]
  (nodes,edges,gets,forces,signals,checks,reruns,misses,aligned,puts,visits,exact,joins,start,leaves,longest,initialExact,initialMatches,losers)=stats
  assert len(curve)==129
  out[w][k]=dict(edit=cost,avg=round(avg,2),stats=stats,curve=curve,bySeed=[[v[0],v[-1]] for v in versions])
  print(w,k,curve[0],cost,curve[-1],visits,checks,reruns,misses,losers,nodes,round(avg,2),longest,[v[0] for v in versions])
Path('tour.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
