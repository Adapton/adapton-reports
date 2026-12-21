"""Run after bash build.sh. Delete samples/ when changing implementation."""
import json, statistics as st, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
shapes='head tail shortcut arm rings ring spare bridge'.split()
seeds=range(12345,12348)
sizes=(1024,4096)
ks=[0,5,6,7,8]
cache=Path('samples')
cache.mkdir(exist_ok=True)
def job(q):
 n,shape,seed,mode=q
 path=cache/f'{n}-{shape}-{seed}-{mode}-{7 if mode=="time" else 1}.json'
 if path.exists():return json.loads(path.read_text())
 orders=ks if shape not in ('ring','bridge','spare') else [0,6]
 if mode=='check' and n==4096:orders=[6]
 out={str(k):[]for k in orders}
 for rep in range(7 if mode=='time' else 1):
  shift=(seed+rep)%len(orders)
  for k in orders[shift:]+orders[:shift]:
   cmd=['./'+('count' if mode=='count'else 'time')+'-run',str(n),shape,str(seed),str(k),mode]
   data=[list(map(int,row.split())) for row in subprocess.check_output(cmd,text=True).splitlines()]
   assert len(data)==33
   assert all(r[-2:] == [-1,-1] if i%2==0 else min(r[-2:])>=0 for i,r in enumerate(data))
   assert all(data[i][7]==data[i+1][7] for i in range(1,33,2))
   if out[str(k)]:assert [v[-2:]for v in data]==[v[-2:]for v in out[str(k)][0]]
   out[str(k)].append(data)
 path.write_text(json.dumps(out))
 return out
def cross(a,b):
 i=max((i for i,(x,y)in enumerate(zip(a,b))if x>=y),default=-1)+1
 return i if i<len(a)else None
def curve(a):return list(map(st.median,zip(*a)))
def summarize():
 rows=[]
 for n in sizes:
  for shape in shapes:
   t=[job((n,shape,s,'time'))for s in seeds]
   c=[job((n,shape,s,'count'))for s in seeds]
   for k in t[0]:
    times=[curve([[v[0] for v in r]for r in g[k]])for g in t]
    median=curve(times)
    per=st.median(b[0]-a[0]for g in t for r in g[k]for a,b in zip(r,r[1:]))
    counts=[[v[1:8] for v in g[k][0]] for g in c]
    for g,h in zip(c,t):
     expected=[v[-2:]for v in g['0'][0]]
     assert all([v[-2:]for v in r]==expected for r in h[k]+g[k])
     assert [v[7]for v in g[k][0]]==[v[7]for v in g['0'][0]]
    if k=='0':
     base,bs,bper=median,times,per
    peaks=list(map(max,zip(*(r for group in counts for r in group[1:]))))
    row=dict(n=n,shape=shape,k=int(k),us=median,bySeed=times,editUs=per,perEdit=bper/per,
     startup=median[0]/base[0],cross=cross(median,base),seeds=[cross(a,b)for a,b in zip(times,bs)],
     speed=base[-1]/median[-1],peaks=peaks,blocks=c[0][k][0][0][8],longest=c[0][k][0][0][9],
     counts=counts,edges=[[v[-2:]for v in g[k][0][1::2]]for g in c])
    rows.append(row)
    print(n,shape,k,round(row['startup'],2),row['cross'],row['seeds'],round(row['speed'],2),peaks,flush=True)
 for n in sizes:Path(str(n)+'.json').write_text(json.dumps([r for r in rows if r['n']==n],separators=(',',':'))+'\n')
if __name__=='__main__':
 for mode in ['time','count','check']:
  jobs=[(n,s,i,mode) for n in sizes for i in seeds for s in shapes]
  with ThreadPoolExecutor(1 if mode=='time' else 5)as pool:list(pool.map(job,jobs))
  print('finished',mode,flush=True)
  if mode=='count':summarize()
