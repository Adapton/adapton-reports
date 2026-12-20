"""Pointwise CPU medians and direct repair counters. Run in this directory."""
import csv,json,statistics as st,math
from collections import defaultdict
from pathlib import Path
def read(name,stem='handles'):
 p=Path(stem+'-'+name+'.csv')
 if p.exists():
  for a,b,c,v,*xs in csv.reader(p.open()):
   yield (int(a),int(b),v,int(c)),list(map(int,xs))
def med(xs):return list(map(st.median,zip(*xs)))
def leads(a,b):
 return [next((i for i in range(129)if a[i]<b[i]),None),next((i+1 if i<128 else None for i in reversed(range(129))if a[i]>=b[i]),0)]
seeds=[12345,12346,12347]
runs=defaultdict(dict)
for key,(rep,*xs)in read('time'):
 assert len(xs)==129 and xs==sorted(xs) and rep not in runs[key]
 runs[key][rep]=xs
def curve(n,k,v,s):
 rs=runs[n,k,v,s]
 assert sorted(rs)==[1,2,3,4]
 return med(rs.values())
checks=dict(read('check'))
work=defaultdict(list)
for key,x in read('count'):work[key].append(x)
stress=defaultdict(list)
for key,x in read('count','heads'):stress[key].append(x)
verified=dict(read('check','heads'))
results=[]
for n,k,v in sorted(set(a[:3]for a in runs if a[2]!='fresh')):
 pairs=[(curve(n,k,v,s),curve(n,0,'fresh',s))for s in seeds]
 a,b=map(med,zip(*pairs))
 r=dict(n=n,k=k,variant=v,inc=a,fresh=b,lead=leads(a,b),seed=[leads(*p)[1]for p in pairs],startup=a[0]/b[0],speed=[b[i]/a[i]for i in [8,32,128]])
 if all((n,k,v,s)in checks for s in seeds):
  r['shape']=[checks[n,k,v,s]for s in seeds]
  edits=[]
  for s in seeds:
   xs=work[n,k,v,s]
   assert [x[0] for x in xs]==list(range(129)) and len({x[1] for x in xs})==129
   assert [x[1:3]for x in xs]==[x[1:3]for x in work[n,7,'direct',s]]
   assert all(x[10]==x[12] for x in xs[1:])
   edits.extend([[s]+x for x in xs[1:]])
  def describe(j):
   ys=sorted(x[j] for x in edits)
   return [st.median(ys),ys[math.ceil(.95*len(ys))-1],max(ys),*max(edits,key=lambda x:x[j])[:3]]
  r['stats']=[describe(j) for j in range(4,15)]
  if v=='direct' and 8<=k<=10 and len(verified)==27:
   edits=[]
   for s in seeds:
    key=n,k,v,s
    xs=stress[key]
    assert verified[key]==checks[key]
    assert [x[0]for x in xs]==list(range(checks[key][0]))
    assert all(x[10]==x[12] and x[11]==1 for x in xs[1:])
    edits.extend([[s]+x for x in xs[1:]])
   r['heads']=[describe(j) for j in range(4,15)]
   r['targeted']=len(edits)
 results.append(r)
 print(n,k,v,round(r['startup'],2),r['lead'],r['seed'],*[round(x,2)for x in r['speed']], [x[2]for x in r.get('stats',[])])
if len(results)==len(checks)//3==25:
 assert len(runs)==84 and len(work)==75 and all('stats'in r for r in results)
 assert sum('heads'in r for r in results)==9
 Path('handles.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
