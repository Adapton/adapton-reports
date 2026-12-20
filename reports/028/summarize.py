"""Summarize measure.cjs output. Inputs are cumulative microseconds."""
import json,os,statistics
from pathlib import Path
med=statistics.median
def cross(a,b):
 last=max((i for i in range(129) if a[i]>=b[i]),default=-1)
 return last+1 if last<128 else None
results={}
for path in sorted(Path(os.environ['OUT']).glob('*0000.json')):
 for raw in json.loads(path.read_text()):
  name=raw['test']
  rep=raw['times']
  assert len(rep)==9
  times={};per={};seed={}
  for c in ['fresh','inc']:
   runs=[[round(x*1000) for x in v[c]] for v in rep]
   assert all(len(v)==129 and v==sorted(v) for v in runs)
   seed[c]=[list(map(med,zip(*runs[i:i+3])))for i in [0,3,6]]
   times[c]=list(map(med,zip(*seed[c])))
   per[c]=med(y-x for v in runs for x,y in zip(v,v[1:]))
  a,b=times['inc'],times['fresh']
  assert all(len(x)==774 for x in raw['counts'])
  peaks=[max(max(s[i+6::6]) for s in raw['counts'])for i in range(6)]
  row=dict(n=raw['n'],k=raw['k'],a=a,b=b,cross=cross(a,b),seeds=list(map(cross,seed['inc'],seed['fresh'])),fresh=per['fresh'],repair=per['inc'],peaks=peaks)
  print(name,row['n'],row['k'],round(a[0]/b[0],2),row['cross'],row['seeds'],round(per['fresh']/per['inc'],2) if per['inc'] else None,round(b[-1]/a[-1],2),peaks)
  results.setdefault(name,[]).append(row)
Path('browser.json').write_text(json.dumps(results,separators=(',',':')))
