"""Pack observations from one sweep, then calculate crossovers without extrapolation."""
import json,sys,csv
from pathlib import Path
from itertools import accumulate
from statistics import median
sizes=[10000,50000,100000,1000000]
shapes=['gaussian','disk','circle']
seeds=range(12345,12348)
metrics='gets forces signals checks reruns misses readers puts entries leaf'.split()
def pack(d):
 out={}
 for n in sizes:
  for w in shapes:
   rows=out[f'{n}-{w}']=[]
   for s in seeds:
    def get(m):
     with (d/f'{n}-{w}-{s}-{m}.csv').open() as f:
      return [list(map(int,r[4:])) for r in csv.reader(f)]
    t,c=get('time'),get('counts')
    assert len(t)==len(c)==129 and t[0][:4]==c[0][:4]
    ids=[r[5]for r in t[1::2]]
    assert len(set(ids))==64 and all(0<i<n-1 for i in ids)
    assert ids==[r[5]for r in t[2::2]]
    row=dict(seed=s,tree=t[0][:4],ids=ids,work=[r[7:]for r in c[1:]])
    for m in ['counts','time','static','fresh']:
     a=get(m)
     assert len(a)%2==1 and all(x[4:6]==y[4:6]for x,y in zip(a,t))
     if m!='counts':row[m]=[x[6]for x in a]
    rows.append(row)
   for m in ['static','fresh']:
    for r in rows:
     assert len(r[m])==129 or sum(r[m])>max(sum(x['time'])for x in rows)
 Path('runs.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
def cross(a,b):
 # Once a control stops, its last measured total is a lower bound.
 assert len(b)==129 or b[-1]>a[-1]
 wins=[v<b[min(j,len(b)-1)]for j,v in enumerate(a)]
 first=next((j for j,v in enumerate(wins)if v),None)
 final=1+max((j for j,v in enumerate(wins)if not v),default=-1)
 return [first,final if final<129 else None]
def summarize(rows):
 z={}
 for mode in ['time','static','fresh']:
  lines=[list(accumulate(r[mode]))for r in rows]
  limit=min(map(len,lines))
  line=[median(col)for col in zip(*lines)]
  if mode=='time':
   inc=line;individual=lines
   z['initial_us']=inc[0];z['total_us']=inc[-1]
   z['directions_us']=[median(sum(r[mode][j::2])for r in rows)for j in [1,2]]
  else:
   longest=max(map(len,lines))
   lb=[median(l[min(j,len(l)-1)]for l in lines)for j in range(longest)]
   first,last=cross(inc,lb)
   assert last is None or last<limit
   z[mode]=dict(first=first,sustained=last,seed_cross=[cross(a,b) for a,b in zip(individual,lines)],
     measured_through=limit-1,overhead=round(inc[0]/line[0],3),speedup={j:round(line[j]/inc[j],3)for j in sorted({0,1,2,limit-1,8,32,128})if j<limit})
 z['hull']=median(r['tree'][3] for r in rows)
 for direction,steps in [('remove',range(1,129,2)),('restore',range(2,129,2)),('both',range(1,129))]:
  z[direction]={}
  for i,m in enumerate(metrics):
   pairs=[(r['work'][j-1][i],r['seed'],j,r['ids'][(j-1)//2]) for r in rows for j in steps]
   z[direction][m]=[median(x[0]for x in pairs),*max(pairs,key=lambda x:x[0])]
 return z
if len(sys.argv)>1:pack(Path(sys.argv[1]))
result={k:summarize(v)for k,v in json.loads(Path('runs.json').read_text()).items()}
for k,z in result.items():
 print(k,z['hull'],*[ (z[m]['sustained'],z[m]['overhead'],z[m]['measured_through'])for m in ['fresh','static']],z['directions_us'])
Path('summary.json').write_text(json.dumps(result,indent=1)+'\n')
