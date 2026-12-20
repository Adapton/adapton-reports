"""After replay.py. Output per-edit direct counts and ordered history summaries."""
import os,subprocess,json,collections
from pathlib import Path
root=Path(os.getenv('BIN','.')).resolve()
out=[]
for n in [10000,50000]:
 for k in [8,9]:
  for seed in [12345,12346,12347]:
   def run(lang,mode):
    cmd=[root/('instrumented' if mode!='time' else 'bench'),mode,'anchor',str(seed),'random','1',str(k),str(n)] if lang=='ml' else [root/('counts' if mode=='count' else 'build/target/release/replay'),'sort',str(n),str(k),str(seed),'inc',mode]
    return subprocess.check_output(cmd,text=True,env=dict(os.environ,END='128')).splitlines()
   rs=[list(map(int,x.split())) for x in run('rs','count')]
   ml=[list(map(int,x.split(',')[3:])) for x in run('ml','count')]
   assert len(ml)==len(rs)==129
   row=dict(n=n,k=k,seed=seed,edits=[a[1:3] for a in ml],ml=[[a[j] for j in (3,6,7,8,13)] for a in ml],rs=[[a[j] for j in (0,1,2,4,5)] for a in rs])
   print(n,k,seed,collections.Counter(tuple(a-b for a,b in zip(r,m)) for r,m in zip(row['rs'][1:],row['ml'][1:])).most_common(3),flush=True)
   out.append(row)
Path('matched.json').write_text(json.dumps(out,separators=(',',':')))
n,k,seed=50000,9,12345
def events(lang):
 steps=[]
 for line in run(lang,'history'):
  if line.startswith('@'):
   steps.append([]);assert int(line[1:])==len(steps)-1
  else:
   e=json.loads(line)
   steps[-1].append(e)
 for step in steps:
  stack=[]
  for e in step:
   if e['type']=='forceBegin':stack.append(e['edgeId'])
   if e['type']=='forceEnd':assert stack.pop()==e['edgeId']
  assert not stack
 return steps
def summarize(steps):
 types=['edgeSignaled','repairBegin','aligned','reevaluated','edgeAligned','addEdge','removeEdge','forceBegin','miss']
 def totals(step):
  c=collections.Counter(e['type'] for e in step)
  c.update(e['outcome'] for e in step if 'outcome' in e)
  c['miss']=sum('cacheMiss' in e for e in step)
  return [c[t] for t in types]
 return dict(fields=types,counts=list(map(totals,steps)),repairs=[[[e['nodeId'][0],e['outcome']] for e in step if e['type']=='repairEnd'] for step in steps])
for lang in ['ml','rs']:
 t=events(lang)
 Path(lang+'-events.json').write_text(json.dumps(summarize(t),separators=(',',':')))
 print(lang,len(t),summarize(t)['counts'][1],flush=True)

# Compact names. Signed one-based index, positive for a rerun.
for lang in ['ml','rs']:
 path=Path(lang+'-events.json')
 data=json.loads(path.read_text())
 ids={}
 data['repairs']=[[ids.setdefault(name,len(ids)+1)*(1 if status=='reevaluated' else -1) for name,status in seq] for seq in data['repairs']]
 data['names']=list(ids)
 path.write_text(json.dumps(data,separators=(',',':')))
