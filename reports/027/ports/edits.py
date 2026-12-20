"""Independent repeat. Each vector holds startup then individual elapsed ns."""
import json,os,subprocess,statistics
from pathlib import Path
root=Path(os.getenv('BIN','.')).resolve()
for name in ['sort','reverse','quad','cluster','scope-general1','scope-general8','scope-bespoke1','scope-bespoke8']:
 rows=json.load(open(name+'.json'))
 out=[]
 for row in rows:
  n,k=row['n'],row['k']
  samples=[]
  for seed in [12345,12346,12347]:
   for rep in range(3):
    sample={}
    for client in (['inc','fresh'] if (seed+rep)%2 else ['fresh','inc']):
     v=json.loads(subprocess.check_output([root/'timing',name,str(n),str(k),str(seed),client,'time']))
     assert len(v)==129 and sorted(v)==v
     sample[client]=[v[0],*[x-y for x,y in zip(v[1:],v)]]
    samples.append(sample)
  out.append(dict(n=n,k=k,samples=samples))
  def typical(c):return statistics.median(x for s in samples for x in s[c][1:])
  print(name,n,k,typical('fresh'),typical('inc'),round(typical('fresh')/typical('inc'),2),flush=True)
 Path(name+'-edits.json').write_text(json.dumps(out,separators=(',',':')))
