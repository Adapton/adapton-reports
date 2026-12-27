"""Align original Chrome and Modular Editors session paths by program."""
import json,sys,statistics as st
from pathlib import Path
names=['eval','dot','group']
out={}
for root in sys.argv[1:]:
 for f in Path(root).rglob('rows.jsonl'):
  for line in f.read_text().splitlines():
   r=json.loads(line)
   if r['name'] in names:
    key=(r['name'],r['policy'],r['trial'])
    assert key not in out
    out[key]=r
arms=['dev','225','adaptive','monolithic','DefStatics']
for n in names:
 a=out[n,'dev',0]
 for k in arms:
  for i in range(4 if k in arms[3:] else 5):
   b=out[n,k,i]
   assert b['original']==a['original'] and len(b['rows'])==18
   assert all(x[f]==y[f] for x,y in zip(a['rows'],b['rows']) for f in ('sha','diag','keys','kind'))
def summary(k):
 runs=[r for (n,p,i),r in out.items() if p==k]
 rows=[a for r in runs for a in r['rows']]
 bursts=[a for a in rows if a['kind'] in ('burst','correction')]
 forward=[a for a in rows if a['kind'] in ('branch','new branch','burst','correction','edit')]
 return dict(sessions=len(runs),forward_ms=st.mean(a['elapsed'] for a in forward),mixed_s=sum(a['elapsed'] for a in rows)/1000/len(runs),cpu_s=sum(a['cpu'] for a in rows)/1000/len(runs),whole=st.median(a['elapsed'] for a in bursts),last=st.median(a['settled'] for a in bursts),burst_cpu=st.mean(a['cpu'] for a in bursts),early=sum(a['early'] for a in bursts),extra=sum(a['repeat'] for a in bursts),lost=sum(a['lost'] for a in rows))
print(json.dumps({p:summary(p) for p in arms},indent=1))
