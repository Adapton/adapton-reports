import csv,json
from pathlib import Path
from statistics import median as med
from collections import defaultdict
base=Path(__file__).parent
def rows(name):
 with (base/f'rolling-{name}.csv').open() as f:return list(csv.reader(f))
times=defaultdict(list)
for k,s,r,v,*curve in rows('time'):
 c=list(map(int,curve))
 assert len(c)==385 and sorted(c)==c
 times[k,s,v].append(c)
assert len(times)==12 and all(len(t)==6 for t in times.values())
seeds=['12345','12346','12347']
names=['absolute_coord','relative_coord']
events=['open','add','remove','close','add','remove']
work=defaultdict(list)
for k,s,r,v,i,op,*vals in rows('count'):
 if int(i):
  assert events[(int(i)-1)%6]==op
  work[k,v,op].append(list(map(int,vals)))
def median_curve(curves):return [med(col) for col in zip(*curves)]
def cross(a,b):
 return max([j+1 for j,(x,y) in enumerate(zip(a,b))if y>=x],default=0)
out={}
for k in ['8','9']:
 out[k]={}
 for v in names:
  def typical(f):return med(med(f(c)for c in times[k,s,v])for s in seeds)
  cs=[median_curve(times[k,s,v])for s in seeds]
  out[k][v]=median_curve(cs)
  print(k,v,'startup,total',typical(lambda c:c[0]),typical(lambda c:c[-1]))
  for op in ['open','close','add','remove']:
   indices=[i+1 for i in range(384)if events[i%6]==op]
   us=typical(lambda c:sum(c[i]-c[i-1]for i in indices)/len(indices))
   w=work[k,v,op]
   assert len(w)==len(indices)*3
   print(op,round(us,2),[(med(col),max(col))for col in zip(*w)])
 a,b=out[k].values()
 print('ratio,cross',a[-1]/b[-1],cross(a,b))
 for s in seeds:
  x,y=[median_curve(times[k,s,v])for v in names]
  print(s,round(x[-1]/y[-1],3),cross(x,y))
assert len(rows('check'))==12 and all(r[-1]=='385' for r in rows('check'))
assert len(rows('actions'))==3*392
(base/'rolling.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
