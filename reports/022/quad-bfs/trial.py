"""Set PORT to adapton-ml/src. Run bash trial.sh then python3 trial.py in a fresh directory, then python3 histories.py."""
import json,subprocess,statistics
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
med=statistics.median
seeds=[12345,12346,12347]
regions=['start','goal']
clients=[('fresh',8),('project',8),('cached',8)]+[(c,k)for k in [0,1,2,3,4]for c in ['window','wide']]
work=Path('trial-data')
work.mkdir(exist_ok=True)
def job(args):
 region,seed=args
 f=work/f'{mode}-{region}-{seed}.json'
 if f.exists():return
 data=[[]for _ in clients]
 for rep in range(5 if mode=='time' else 1):
  for j in range(len(clients)):
   i=(j+rep+seed)%len(clients)
   c,k=clients[i]
   s=subprocess.check_output(['./new-count' if mode=='count' else './new-time',str(seed),region,c,mode,str(k)],text=True)
   v=[list(map(int,l.split())) for l in s.splitlines()]
   assert len(v)==33
   data[i].append(v)
 for group in data:
  for v in group:assert [x[1:3] for x in v]==[x[1:3]for x in data[0][0]]
 f.write_text(json.dumps(data))
 print(f,flush=True)
def curve(xs):return list(map(med,zip(*xs)))
rows=[]
for mode in ['time','count','check']:
 with ThreadPoolExecutor(4)as pool:list(pool.map(job,[(r,s) for r in regions for s in seeds]))
for r in regions:
 def read(m):return [json.loads((work/f'{m}-{r}-{s}.json').read_text())for s in seeds]
 for i,(c,k)in enumerate(clients):
  a=curve([curve([[x[0]for x in v]for v in d[i]])for d in read('time')])
  counts=[d[i][0]for d in read('count')]
  repairs=sum([v[1:]for v in counts],[])
  peaks=list(map(max,zip(*(x[3:]for x in repairs))))
  if not i:base=a
  j=max((j for j,(x,y)in enumerate(zip(a,base))if x>=y),default=-1)+1
  row=dict(region=r,client=c,k=k,us=a,startup=a[0]/base[0],speed=base[-1]/a[-1],cross=j if j<=32 else None,
           peaks=peaks,medianPops=med(x[7]for x in repairs),unchanged=sum(x[7]==0 for x in repairs),
           changed=sum(v[j][1:3]!=v[j-1][1:3]for v in counts for j in range(1,33)))
  rows.append(row)
  print(r,c,k,round(row['startup'],1),round(row['speed'],2),row['cross'],peaks,row['medianPops'],row['unchanged'],row['changed'])
Path('rejoin.json').write_text(json.dumps(rows,indent=2)+'\n')
