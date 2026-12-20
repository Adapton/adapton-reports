"""Matched wall-clock experiment for both native clients and sharing probe."""
from pathlib import Path
import json,os,statistics,subprocess
root=Path(os.getenv('BIN','.')).resolve()
med=statistics.median
rows=[]
for n,k in [(50000,9),(10000,9),(50000,8),(10000,8)]:
 clients=['ml','rs','shared','mlFresh','rsFresh']
 raw={c:[] for c in clients}
 for seed in range(12345,12348):
  for rep in range(3):
   offset=(seed+rep)%5
   for c in clients[offset:]+clients[:offset]:
    fresh=c.endswith('Fresh')
    if c.startswith('ml'):
     cmd=[root/'bench','time','fresh' if fresh else 'anchor',str(seed),'random',str(rep),str(k),str(n)]
     v=list(map(int,subprocess.check_output(cmd,text=True).split(',')[4:]))
    else:
     cmd=[root/('shared' if c=='shared' else 'timing'),'sort',str(n),str(k),str(seed),'fresh' if fresh else 'inc','time']
     v=json.loads(subprocess.check_output(cmd))
    assert len(v)==129 and sorted(v)==v
    raw[c].append(v)
 def curve(c):
  return [med(med(v[j:j+3]) for j in [0,3,6]) for v in zip(*raw[c])]
 def typical(c):return med(b-a for r in raw[c] for a,b in zip(r,r[1:]))
 row=dict(n=n,k=k)
 for c in clients:
  v=curve(c)
  row[c]=dict(start=v[0],median=typical(c),curve=v)
  if not c.endswith('Fresh'):
   f='mlFresh' if c=='ml' else 'rsFresh'
   u=curve(f)
   last=max([i for i in range(129) if v[i]>=u[i]],default=-1)
   row[c].update(first=next((i for i in range(129) if v[i]<u[i]),None),cross=last+1 if last<128 else None,perEdit=typical(f)/typical(c),speed=u[-1]/v[-1])
  print(n,k,c,{a:round(b,3) if b!=None else None for a,b in row[c].items() if a!='curve'},flush=True)
 rows.append(row)
 Path('compare.json').write_text(json.dumps(rows,separators=(',',':')))
for row in rows:
 for seed in range(12345,12348):
  subprocess.run([root/'shared','sort',str(row['n']),str(row['k']),str(seed),'inc','check'],check=True)
  subprocess.run([root/'bench','check','anchor',str(seed),'random','1',str(row['k']),str(row['n'])],check=True)
