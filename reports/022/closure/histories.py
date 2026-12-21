"""Focused paired traces, separate from timing and performance counters."""
import json,subprocess
from pathlib import Path
rows=json.loads(Path('4096.json').read_text())
traces=[]
for s in ['shortcut','arm','ring','bridge','spare']:
 r=next(r for r in rows if r['shape']==s and r['k']==6)
 h=json.loads(subprocess.check_output(['bash','history.sh','4096',s,'12345','6'],stderr=subprocess.DEVNULL))
 events=[]
 for e in h['events']:
  if e['type']=='timeBegin':i=int(e['span']);events=[]
  events.append(e)
  if e['type']=='timeEnd' and i:
   signals=sum(x['type']=='edgeSignaled' for x in events)
   reruns=sum(x.get('outcome')=='reevaluated' for x in events)
   aligned=sum(x.get('outcome')=='aligned' for x in events)
   assert signals==r["counts"][0][i][0]+1  # history also records the outer force
   assert reruns==r['counts'][0][i][1]
   print(s,i,signals,r['counts'][0][i][0],reruns,aligned)
   traces.append(dict(shape=s,edit=i,edge=r['edges'][0][0],signals=signals,reruns=reruns,aligned=aligned,events=len(events)))
Path('histories.json').write_text(json.dumps(traces,indent=2)+'\n')
