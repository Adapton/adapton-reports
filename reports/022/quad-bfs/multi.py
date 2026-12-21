"""Set PORT, run bash multi.sh and python3 multi.py."""
from concurrent.futures import ThreadPoolExecutor
import json,subprocess,statistics as st
from pathlib import Path
def curve(rows):return list(map(st.median,zip(*rows)))
def cross(x,y):
 i=max((j for j,(a,b)in enumerate(zip(x,y))if a>=b),default=-1)+1
 return i if i<=32 else None
def job(spec):
 n,g,r,seed=spec
 plans=['shared'] if n==1 else ['shared','independent']
 clients=[(p,c)for p in plans for c in ('fresh','cached')]
 data={k:[] for k in clients}
 expected=None
 for rep in range(7):
  for j in range(len(clients)):
   plan,c=key=clients[(j+seed+rep)%len(clients)]
   mode='time' if rep<5 else 'count'
   if rep==6:
    if key!=('shared','cached'):continue
    mode='check'
   cmd=['./multi-'+('count' if mode=='count' else 'time'),str(seed),r,c,mode,'4',str(n),str(g),plan]
   lines=[s.split()for s in subprocess.check_output(cmd,text=True).splitlines()]
   answers=[l[8:]for l in lines]
   if expected==None:expected=answers
   assert len(lines)==33 and answers==expected,cmd
   data[key].append([list(map(int,l[:8]))for l in lines])
 print(spec,flush=True)
 return data
rows=[]
with ThreadPoolExecutor(6)as pool:
 for n,g in [(1,1),(4,1),(16,1),(16,4)]:
  runs=list(pool.map(job,[(n,g,r,s)for r in ['goal','start']for s in range(12345,12348)]))
  for j,r in enumerate(['goal','start']):
   for plan,c in runs[0]:
    d=[x[plan,c]for x in runs[j*3:j*3+3]]
    curves=[curve([[l[0]for l in v]for v in group[:5]])for group in d]
    counts=[[l[1:]for l in group[5]]for group in d]
    a=curve(curves)
    if c=='fresh':
     base=a;seeds=curves
     if plan=='shared':grouped=a
    repairs=[l for v in counts for l in v[1:]]
    row=dict(n=n,g=g,region=r,plan=plan,client=c,us=a,curves=curves,counts=counts,peak=list(map(max,zip(*repairs))),medianPops=st.median(x[4]for x in repairs),cross=cross(a,base),bySeed=[cross(x,y)for x,y in zip(curves,seeds)],speed=base[-1]/a[-1],startup=a[0]/base[0],vsGrouped=grouped[-1]/a[-1])
    rows.append(row)
    print(n,g,r,plan,c,round(row['startup'],2),row['cross'],row['bySeed'],round(row['speed'],2),row['peak'],row['medianPops'],flush=True)
  Path('multi.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
