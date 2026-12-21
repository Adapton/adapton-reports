"""Set PORT, bash priority.sh, then python3 priority.py."""
import json,subprocess,statistics as st
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
med=st.median
clients=[('fresh',0)]+[(c,k)for k in range(6)for c in ('cached','all')]
def sample(job):
 alg,region,seed=job
 data=[[]for _ in clients]
 for rep in range(7 if mode=='time' else 1):
  for j in range(len(clients)):
   i=(j+rep+seed)%len(clients)
   c,k=clients[i]
   s=subprocess.check_output(['./priority-count' if mode=='count' else './priority-time',str(seed),region,c,mode,str(k),alg],text=True)
   v=[list(map(int,l.split()))for l in s.splitlines()]
   assert len(v)==33
   data[i].append(v)
 for group in data:
  for v in group:assert [x[1:3]for x in v]==[x[1:3]for x in data[0][0]]
 return data
def curve(xs):return list(map(med,zip(*xs)))
def cross(a,b):
 j=max((j for j,(x,y)in enumerate(zip(a,b))if x>=y),default=-1)+1
 return j if j<=32 else None
rows=[]
for alg in ['dijkstra','astar']:
 for region in ['goal','start']:
  jobs=[(alg,region,s)for s in range(12345,12348)]
  out={}
  for mode in ['time','count','check']:
   with ThreadPoolExecutor(3)as pool:out[mode]=list(pool.map(sample,jobs))
  for i,(c,k)in enumerate(clients):
   curves=[curve([[x[0]for x in v]for v in d[i]])for d in out['time']]
   a=curve(curves)
   counts=[d[i][0]for d in out['count']]
   repairs=[x[3:]for v in counts for x in v[1:]]
   peaks=list(map(max,zip(*repairs)))
   if not i:base=a;b=curves
   row=dict(algorithm=alg,region=region,client=c,k=k,us=a,bySeedUS=curves,startup=a[0]/base[0],speed=base[-1]/a[-1],cross=cross(a,base),seeds=[cross(x,y)for x,y in zip(curves,b)],peaks=peaks,medianPops=med(x[4]for x in repairs),changed=sum(v[j][1:3]!=v[j-1][1:3]for v in counts for j in range(1,33)),perSeedCounts=[[x[3:]for x in v]for v in counts])
   rows.append(row)
   print(alg,region,c,k,round(row['startup'],2),round(row['speed'],2),row['cross'],row['seeds'],peaks,row['medianPops'],row['changed'],flush=True)
  Path('priority.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
