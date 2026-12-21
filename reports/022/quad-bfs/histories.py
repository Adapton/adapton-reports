"""Run after trial.py. Extract search histories separately from native counters."""
import json,subprocess,statistics as st
from pathlib import Path
rows=[]
for seed in range(12345,12348):
 data=json.loads(Path(f'trial-data/count-goal-{seed}.json').read_text())
 for idx,client,k in [(1,'project',8),(2,'cached',8),(3,'window',0),(4,'wide',0),(12,'wide',4),(None,'retain',0)]:
  if idx is None:
   out=subprocess.check_output(['./new-count',str(seed),'goal',client,'count',str(k)],text=True)
   counts=[list(map(int,l.split()))for l in out.splitlines()]
   assert [x[1:3]for x in counts]==[x[1:3]for x in data[0][0]]
  else:counts=data[idx][0]
  p=subprocess.run(['./new-time',str(seed),'goal',client,'history',str(k)],text=True,capture_output=True,check=True)
  assert [l.split()[1:3] for l in p.stdout.splitlines()]==[list(map(str,x[1:3]))for x in counts]
  args=[];events=[]
  for line in p.stderr.splitlines():
   v=line.split()
   if v[0]=='arg':args.append(v[1:])
   elif v[0]=='edit':i,u=map(int,v[1:])
   elif v[0]=='end':
    if i:
     def num(kind):return sum(e[1]==kind for e in events)
     def sig(tag):return sum(e[1]=='signal' and e[4]=='get' and tag in e[-1]for e in events)
     work=[j for j,e in enumerate(events)if e[1] in ('rerun','miss')]
     calls=[e[-1]for e in events[(work[-1]+1 if work else len(events)):]if e[1]=='cached']
     counters=counts[i][3:]
     assert counters[1]==num('rerun') and counters[2]==num('miss'),(counters,events[:5])
     row=dict(seed=seed,client=client,k=k,edit=i,tile=u,events=int(v[1]),bucket=sig('-bucket'),trie=sig('(/'),rerun=num('rerun'),miss=num('miss'),aligned=num('aligned'),suffix=calls[-1] if calls else None,compared=len(args),different=[sum(a[j]=='false'for a in args)for j in (1,2,3)],counts=counters)
     if seed==12345 and i==1:row.update(excerpt=[' '.join(e)for e in events],args=args)
     rows.append(row)
    args=[];events=[]
   else:events.append(v)
for client in sorted(set((r['client'],r['k'])for r in rows)):
 a=[r for r in rows if (r['client'],r['k'])==client]
 print(client,len(a),[sum(bool(r[k])for r in a)for k in ['suffix','trie','miss','bucket']],sum(r['compared']for r in a),list(map(sum,zip(*(r['different']for r in a)))),sum(r['trie']for r in a),sum(r['counts'][4]>0 for r in a),a[0]['suffix'],a[0]['counts'])
Path('histories.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
