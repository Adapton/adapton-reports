"""After PORT=... python3 scaled.py run python3 scale-products.py."""
from sweep import curve,cross,ThreadPoolExecutor,subprocess,Path,json,st
med=st.median
def job(arg):
 seed,side=arg
 f=folder/f'{dist}-{n}-{seed}-{side}-{phase}.json'
 if f.exists():return json.loads(f.read_text())
 data=[[]for _ in clients]
 for rep in range(3 if phase=='time' else 1):
  for j in range(len(clients)):
   i=(j+rep+seed)%len(clients)
   client,k=clients[i]
   cmd=['./scaled-'+('count' if phase=='count' else 'time'),str(seed),dist,str(k),side,client,phase,str(n)]
   a=[list(map(int,l.split()))for l in subprocess.check_output(cmd,text=True).splitlines()]
   assert len(a)==33 and len(a[0])==11
   data[i].append(a)
 f.write_text(json.dumps(data))
 return data
folder=Path('size-samples')
folder.mkdir(exist_ok=True)
jobs=[(s,r)for r in ['A','B']for s in [12345,12346,12347]]
def summarize():
 rows=[]
 for side,offset in [('A',0),('B',3)]:
  for i,(c,k)in enumerate(clients):
   samples=[x[i]for x in out['time'][offset:offset+3]]
   curves=[curve([[l[0]for l in rep]for rep in s])for s in samples]
   full=curve([curve([[l[0]+l[9]for l in rep]for rep in s])for s in samples])
   core=curve([curve([[l[0]-l[8]for l in rep]for rep in s])for s in samples])
   editMedian=med(l[0]-prev[0] for group in samples for rep in group for prev,l in zip(rep,rep[1:]))
   a=curve(curves)
   prep=med(med(rep[0][8] for rep in s)for s in samples)
   counts=[[l[1:7]for l in x[i][0]]for x in out['count'][offset:offset+3]]
   if i==0:b=a;bs=curves;bf=full;bc=core;editBase=editMedian
   peaks=list(map(max,zip(*(v for s in counts for v in s[1:]))))
   print(dist,n,side,c,k,round(a[0]/b[0],2),cross(a,b),round(b[-1]/a[-1],2),peaks,flush=True)
   rows.append(dict(dist=dist,n=n,side=side,client=c,k=k,us=a,bySeed=curves,prep=prep,perEdit=editBase/editMedian if editMedian else None,editMedian=editMedian,first=next((i for i,(x,y)in enumerate(zip(a,b))if x<y),None),generated=full,prepared=core,coreCross=cross(core,bc),counts=counts,peaks=peaks,startup=a[0]/b[0],cross=cross(a,b),seeds=[cross(x,y)for x,y in zip(curves,bs)],speed=b[-1]/a[-1],totalStartup=full[0]/bf[0],totalCross=cross(full,bf),strips=samples[0][0][0][7],longest=samples[0][0][0][10]))
 return rows
grid=[('dense',128),('sparse',512),('dense',256),('sparse',1024),('sparse',2048),('dense',512),('sparse',4096)]
for phases in [('time','count'),('check',)]:
 rows=[]
 for dist,n in grid:
  ks=list(range(2,7) if dist=='dense' else range(3 if n<=1024 else 4,9))
  clients=[('fresh',4)]+[('inc',k)for k in ks]
  out={}
  for phase in phases:
   with ThreadPoolExecutor(6 if phase!='check' or n<4096 else 3)as pool:out[phase]=list(pool.map(job,jobs))
  if 'count' in out:
   rows.extend(summarize())
   for kind in ['dense','sparse']:
    Path(kind+'-scale.json').write_text(json.dumps([x for x in rows if x['dist']==kind],separators=(',',':'))+'\n')
  else: print('verified',dist,n,flush=True)
