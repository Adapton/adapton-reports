import json,csv,statistics
from pathlib import Path
med=statistics.median
d=Path('histories')
with open('repairs.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('variant order edit distance first pops spans writes puts gets forces misses reevaluations reuses'.split())
 for mode in ['base','split','branch']:
  for order in ['forward','reverse']:
   p=d/(mode+'-'+order)
   h=json.load(open(p.with_suffix('.json')))
   counts=[e['counts'] for e in h['events'] if e['type']=='timeEnd']
   spans=list(csv.reader(open(p.with_suffix('.spans'))))
   assert len(counts)==5
   for i,r in enumerate(csv.reader(open(p.with_suffix('.csv')))):
    assert sum(int(x[5]) for x in spans if int(x[0])==i) <= int(r[7]) # repair may evaluate begin before root replays
    w.writerow([mode,order,i,*r[10:],*r[7:10],*counts[i]])
  runs=[]
  for seed in range(12345,12348):
   data=list(csv.reader(open(d/f'{mode}-{seed}.timing')))
   runs.append([])
   for a in ['BF','BC']:
    trials=[[float(r[6]) for r in data if r[3]==a and int(r[4])==t] for t in range(1,10)]
    assert all(len(t)==65 for t in trials)
    runs[-1].append(list(map(med,zip(*trials))))
  for col in zip(*runs):
   t=list(map(med,zip(*col)))
   print(mode,t[0],t[1],t[64],(t[64]-t[1])/63)
with open('rejoin.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['variant','edit','fresh_us','adapton_us'])
 for mode in ['base','split','branch','long']:
  lines=[]
  for seed in range(12345,12348):
   data=list(csv.reader(open(d/f'{mode}-{seed}.timing')))
   by=[]
   for alg in ['BF','BC']:
    trials=[[float(r[6]) for r in data if r[3]==alg and int(r[4])==t] for t in range(1,10)]
    assert all(len(t)==(513 if mode=='long' else 65) for t in trials)
    by.append(list(map(med,zip(*trials))))
   lines.append(by)
  x,y=[list(map(med,zip(*col))) for col in zip(*lines)]
  for i,(a,b) in enumerate(zip(x,y)):w.writerow([mode,i,a,b])
  print(mode,x[-1],y[-1],next((i for i in range(len(x)) if y[i]<x[i]),None),max(i for i in range(len(x)) if y[i]>=x[i])+1)
with open('events.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['method','edit','time','event','identity','outcome'])
 for mode in ['base','split','branch']:
  h=json.load(open(d/f'{mode}-forward.json'))
  for e in h['events']:
   if e['type']=='timeBegin':edit=e['span']
   if e['type']=='repairEnd' or (e['type']=='edgeSignaled' and e['edgeId'] in ['1587','1590']):
    w.writerow([mode,edit,e['metaTime'],e['type'],e.get('nodeId',[e.get('edgeId')])[0],e.get('outcome','')])
