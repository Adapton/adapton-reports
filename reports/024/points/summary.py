import csv,json
from statistics import median
from pathlib import Path
p=Path(__file__).parent
rows=list(csv.reader((p/'time.csv').open()))
counts=[list(map(int,r)) for r in csv.reader((p/'count.csv').open())]
def med(a):return list(map(median,zip(*a)))
def sustained(a,b):
 i=1+max((i for i in range(129)if a[i]<=b[i]),default=-1)
 return i if i<=128 else '—'
for k in range(7,11):
 curves=[]
 for seed in range(12345,12348):
  ab=[]
  for flag in ['false','true']:
   vals=[list(map(int,r[5:]))for r in rows if r[1]==str(k)and r[2]==str(seed)and r[4]==flag]
   assert len(vals)==3 and all(len(v)==129 for v in vals)
   ab.append(med(vals))
  curves.append(ab)
 a,b=map(med,zip(*curves))
 work=[r[5:] for r in counts if r[1]==k and r[3]]
 assert len(work)==384
 print(k,round(b[0]/a[0],2),sustained(a,b),[sustained(*c) for c in curves],[round(a[i]/b[i],2) for i in (8,32,128)],[(median(c),max(c))for c in zip(*work)])
for prefix in ['','split-']:
 d=json.loads((p/(prefix+'history.json')).read_text())
 events=d['events']
 cuts=[i for i,e in enumerate(events)if e['type']=='addNode' and e['nodeId'][0].endswith('-items')][-2:]+[len(events)]
 print(prefix,cuts,[(sum(e['type']=='edgeSignaled' for e in events[a:b]),sum(e['type']=='repairBegin' for e in events[a:b])) for a,b in zip(cuts,cuts[1:])])
