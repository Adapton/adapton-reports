"""Run bash diagnose.sh with PORT set, then python3 diagnosis.py."""
from pathlib import Path
import json,statistics,subprocess,re
med=statistics.median
def curve(xs):return list(map(med,zip(*xs)))
def cross(a,b):
 j=max((j for j,(x,y)in enumerate(zip(a,b))if x>=y),default=-1)+1
 return j if j<=32 else None
out=[];details=[]
original=json.load(open('priority.json'))
for alg,region,index in [('dijkstra','goal',2),('astar','goal',28),('dijkstra','start',20),('astar','start',19)]:
 raw=next(r for r in original if r['algorithm']==alg and r['region']==region and r['k']==4 and r['client']=='cached')
 variants=[('fresh','original'),('fresh','guard'),('cached','original'),('cached','guard'),('cached','split')]
 def run(seed,i,mode):
  c,policy=variants[i]
  p=subprocess.run(['./diag-count' if mode=='count' else './diag-time',str(seed),region,c,mode,'4',alg,policy],capture_output=True,text=True,check=True)
  a=[list(map(int,l.split()))for l in p.stdout.splitlines()]
  assert len(a)==33
  if mode=='history':
   block=re.split(r'end [0-9]+\n',p.stderr)[index]
   events=block.splitlines()
   counts=data[i][1][index][3:]
   assert sum(' rerun ' in l for l in events)==counts[1] and sum(' miss ' in l for l in events)==counts[2]
   details.append(dict(algorithm=alg,region=region,edit=index,policy=policy,counts=counts,history=events,answerBefore=a[index-1][1:3],answerAfter=a[index][1:3]))
  return a
 seeds=range(12345,12348)
 times=[[[] for _ in seeds]for _ in variants]
 for rep in range(7):
  for j,s in enumerate(seeds):
   for k in range(5):
    i=(k+j+rep)%5
    times[i][j].append(run(s,i,'time'))
 data=[[run(s,i,'count') for s in seeds]for i in range(5)]
 assert [[x[3:9] for x in t]for t in data[2]]==raw['perSeedCounts']
 for i,(c,policy) in enumerate(variants):
  if i>=2:run(12346,i,'history')
  for j,s in enumerate(seeds):
   expected=[x[1:3]for x in data[0][j]]
   for v in [*times[i][j],data[i][j],run(s,i,'check')]:assert [x[1:3]for x in v]==expected
  curves=[curve([[x[0] for x in t]for t in group])for group in times[i]]
  a=curve(curves)
  if i<2:
   if i==0:base=a
   else:guard=a
  b=guard if policy=='guard' else base
  counts=[[x[3:] for x in t]for t in data[i]]
  worst=list(map(max,zip(*(x for v in counts for x in v[1:]))))
  row=dict(algorithm=alg,region=region,client=c,policy=policy,curves=curves,median=a,counts=counts,worst=worst,cross=cross(a,b),speed=b[-1]/a[-1])
  out.append(row)
  print(alg,region,c,policy,counts[1][index],worst,row['cross'],round(row['speed'],2),flush=True)
 Path('diagnosis.json').write_text(json.dumps(dict(runs=out,details=details),separators=(',',':'))+'\n')
# Recompute exact ordered-pair changes without including the new tile as an endpoint.
pairs={}
for r,i in [('goal',2),('goal',28),('start',19),('start',20)]:
 result=subprocess.check_output(['./audit','12346',r,'cached','count','4','dijkstra','original',str(i)],text=True)
 pairs[r+str(i)]=list(map(int,result.split()))
Path('pair-counts.json').write_text(json.dumps(pairs,indent=2)+'\n')
