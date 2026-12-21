"""Run with 'time', then 'check'. Requires capbuild.py and bash plainbuild.sh."""
from scale import run,root,seeds,policies,cpus,ThreadPoolExecutor,os,json,subprocess,sys,Path
out=Path('prefix-samples')
out.mkdir(exist_ok=True)
n=100000
cuts=[tuple(map(int,l.split())) for l in (root/'positions').read_text().splitlines()]
def fresh(k,lang,seed,p,check):
 args=[n,seed,max(1,n*p//100),int(check)]+[i for i,h in cuts if h>=k and i<n]
 s=subprocess.check_output([root/('plain'+lang),*map(str,args)],text=True)
 return list(map(int,s.splitlines())) if check else json.loads(s)
def execute(job):
 k,lang,seed=job
 f=out/f'{mode}-{k}-{lang}-{seed}.json'
 if f.exists():return
 if mode=='time':
  clients=[0,-100,310,-10,410,325,-25,425,350,-50,450,100,-1]
  raw={d:[] for d in clients}
  for rep in range(3):
   offset=(seed+rep*5)%len(clients)
   for d in clients[offset:]+clients[:offset]:
    v=fresh(k,lang,seed,(-d)%100,False) if d<-1 else run(n,k,lang,seed,d,'time')
    assert len(v)==129 and sorted(v)==v
    raw[d].append(v)
 else:
  raw={}
  for p in [0,10,25,50]:
   lengths=fresh(k,lang,seed,p,True)
   if p==0:
    args=['sort',n,k,seed,'inc','check'] if lang=='rs' else ['check','anchor',seed,'random',1,k,n]
    s=subprocess.check_output([root/('cap'+lang),*map(str,args)],text=True,env=dict(os.environ,DEMAND='0'))
    ref=[int(l.split(',')[-1]) for l in s.splitlines()]
   else:
    ref=json.loads((Path('scale-samples')/f'check-{n}-{k}-{seed}.json').read_text())[str(300+p)][0]
   assert lengths==ref,(job,p,[(i,x,y) for i,(x,y) in enumerate(zip(lengths,ref)) if x!=y][:4])
   raw[p]=lengths
  for d in [0,100]:raw[d+1000]=run(n,k,lang,seed,d,'count')
 f.write_text(json.dumps(raw,separators=(',',':')))
 print(f,flush=True)
def lane(i):
 if len(cpus)>=8:os.sched_setaffinity(0,{cpus[i]})
 for s in seeds[i%4::4]:
  for k in ([8,9] if i%2 else [9,8]):execute((k,'ml' if i<4 else 'rs',s))
if __name__=='__main__':
 for mode in sys.argv[1:]:
  with ThreadPoolExecutor(8) as pool:list(pool.map(lane,range(8)))
