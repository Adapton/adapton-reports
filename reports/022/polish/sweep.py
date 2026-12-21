import statistics as st,json,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def curve(xs):return list(map(st.median,zip(*xs)))
def cross(a,b):
 j=max((i for i,(x,y)in enumerate(zip(a,b))if x>=y),default=-1)+1
 return j if j<len(a)else None
def job(seed):
 data=[[]for _ in clients]
 for rep in range(5):
  for j in range(len(clients)):
   i=(j+rep+seed)%len(clients)
   client,k=clients[i]
   mode='time' if rep<3 else ('count' if rep==3 else 'check')
   cmd=['./hull-'+('count' if mode=='count'else 'time'),str(seed),str(n),dist,str(k),client,mode,edit]
   a=[list(map(int,l.split()))for l in subprocess.check_output(cmd,text=True).splitlines()]
   assert len(a)==33
   data[i].append(a)
 return data
if __name__=='__main__':
 rows=[]
 for n in [10000,50000]:
  for dist in ['gaussian','disk','circle']:
   for edit in ['random','pivot']:
    clients=[('fresh',7),('stream',7),('isolate',7),('isolate',9)]
    with ThreadPoolExecutor(3)as p:data=list(p.map(job,[12345,12346,12347]))
    for i,(c,k)in enumerate(clients):
     samples=[x[i]for x in data]
     a=curve([curve([[l[0]for l in rep]for rep in s[:3]])for s in samples])
     counts=[[l[1:]for l in s[3]]for s in samples]
     if i==0:b=a
     peaks=list(map(max,zip(*(v for s in counts for v in s[1:]))))
     print(n,dist,edit,c,k,round(a[0]/b[0],2),cross(a,b),round(b[-1]/a[-1],2),peaks,flush=True)
     rows.append(dict(n=n,dist=dist,edit=edit,client=c,k=k,us=a,counts=counts,peaks=peaks,startup=a[0]/b[0],cross=cross(a,b),speed=b[-1]/a[-1]))
    Path('hull.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
