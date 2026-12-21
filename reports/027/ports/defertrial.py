"""After firsttrial.py and defer.py, time all clients together, then check the added client."""
from firsttrial import *
clients=clients+['defer']
dest=Path('defer-samples')
dest.mkdir(exist_ok=True)
def trial(i):
 if len(cpus)>=6:os.sched_setaffinity(0,{cpus[i]})
 lang=['rs','ml'][i%2]
 k=8+i//2
 for seed in seeds:
  name=f'{mode}-{k}-{lang}-{seed}.json'
  f=dest/name
  if f.exists():continue
  if mode=='time':
   data={x:[] for x in clients}
   for rep in range(len(clients)):
    off=(seed+rep+i)%len(clients)
    for x in clients[off:]+clients[:off]:
     v=sample(k,lang,seed,x,mode)
     assert len(v)==129 and sorted(v)==v
     data[x].append(v)
  else:
   data=json.loads((out/name).read_text())
   v=sample(k,lang,seed,'defer',mode)
   if mode=='check':assert v==data
   else:data['defer']=v
  f.write_text(json.dumps(data,separators=(',',':')))
  print(f,flush=True)
if __name__=='__main__':
 for mode in ['time','count','check']:
  with ThreadPoolExecutor(6) as pool:list(pool.map(trial,range(6)))
