"""After scale.py time count and scalecheck.py, produce scale.json."""
from scale import work,seeds,groups,policies
from pathlib import Path
from statistics import median
import json

def cross(a,b):
 i=max((j for j in range(129) if a[j]>=b[j]),default=-1)+1
 return i if i<=128 else None

def curve(series):
 return list(map(median,zip(*series)))

def times(samples):
 return median(y-x for sample in samples for rep in sample for x,y in zip(rep,rep[1:]))

def load(kind,n,k,lang,seed):
 return json.loads((work/f'{kind}-{n}-{k}-{lang}{seed}.json').read_text())

rows=[]
for n,k,lang in groups:
 t=[load('time',n,k,lang+'-',s) for s in seeds]
 c=[load('count',n,k,lang+'-',s) for s in seeds]
 if lang=='rs':rust=c
 else:assert rust==c
 q=[load('check',n,k,'',s) for s in seeds]
 for d in policies:
  runs=[[x[str(i)] for x in t] for i in [d,-1]]
  a,b=[[curve(sample) for sample in run] for run in runs]
  repair,fresh=map(times,runs)
  counts=[x[str(d)][1:] for x in c]
  lengths,extras=zip(*(x[str(d)] for x in q))
  sizes=sum(lengths,[])
  look=sum(extras,[])
  assert len(sizes)==len(look)==903 and all(len(v)==128 for v in counts)
  def peaks(j):return list(map(max,zip(*sum(counts[:j],[]))))
  first3=dict(cross=cross(curve(a[:3]),curve(b[:3])),peaks=peaks(3),look=max(look[:387]))
  if (lang,n,k,d) in [("rs",100000,8,350),("rs",100000,8,450)]:
   diagnostic=dict(seed=12346,startups=[r[0] for r in runs[0][1]],initialCounts=c[1][str(d)][0],first24Peaks=list(map(max,zip(*counts[1][:24]))))
  else:diagnostic=None
  rows.append(dict(lang=lang,n=n,k=k,d=d,a=curve(a),b=curve(b),cross=cross(curve(a),curve(b)),
    seeds=list(map(cross,a,b)),fresh=fresh,repair=repair,perEdit=fresh/repair,
    peaks=peaks(7),typicalCounts=list(map(median,zip(*sum(counts,[])))),first3=first3,diagnostic=diagnostic,
    initial=[x[0] for x in lengths],lengths=[min(sizes),max(sizes)],short=0,
    look=[median(look),max(look)],full=sum(x+y==n for x,y in zip(sizes,look)),
    seedMax=list(map(max,extras)),beyond=sum(x>0 for x in look),
    worstWork=list(max((row[-1],s,i) for s,v in zip(seeds,counts) for i,row in enumerate(v,1))[1:])))
assert len(rows)==48
Path('scale.json').write_text(json.dumps(rows,separators=(',',':')))
