"""After capbuild.py run python3 scale.py time, then python3 scale.py count.
Keep worker samples in a fresh temporary directory. Linux CPU affinity is optional."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys,os,json,subprocess
root=Path(os.getenv('BIN','.')).resolve()
work=Path(os.getenv('SAMPLES','scale-samples'))
work.mkdir(exist_ok=True)
seeds=list(range(12345,12352))
policies=[310,410,325,425,350,450]
clients=[-1]+policies
groups=[(n,k,lang) for n in [50000,100000] for k in (8,9) for lang in ['rs','ml']]
cpus=sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else []
def run(n,k,lang,seed,d,mode):
 fresh=d==-1
 exe=root/('cap'+lang+('-count' if mode=='count' else ''))
 args=['sort',n,k,seed,'fresh' if fresh else 'inc',mode] if lang=='rs' else [mode,'fresh' if fresh else 'anchor',seed,'random',1,k,n]
 s=subprocess.check_output([exe,*map(str,args)],text=True,env=dict(os.environ,DEMAND=str(100 if fresh else d)))
 if mode=='time':
  times=json.loads(s) if lang=='rs' else list(map(int,s.split(',')[4:]))
  assert len(times)==129 and sorted(times)==times
  return times
 if lang=='rs':return [list(map(int,row.split())) for row in s.splitlines()]
 return [[int(row.split(',')[i])for i in (6,9,10,11,12,17)] for row in s.splitlines()]
def lane(index):
 # Both sizes for the same language/K share a lane. Reverse size order on alternate seeds.
 k=8+index//2
 lang=['rs','ml'][index%2]
 if len(cpus)>=8:os.sched_setaffinity(0,{cpus[2*index]})
 for j,seed in enumerate(seeds):
  for n in ([100000,50000] if (j+index)%2==0 else [50000,100000]):
   path=work/f'{mode}-{n}-{k}-{lang}-{seed}.json'
   if path.exists():continue
   if mode=='time':
    raw={d:[] for d in clients}
    for rep in range(3):
     off=(seed+rep*3)%7
     for d in clients[off:]+clients[:off]:raw[d].append(run(n,k,lang,seed,d,mode))
   else:raw={d:run(n,k,lang,seed,d,mode) for d in policies}
   path.write_text(json.dumps(raw,separators=(',',':')))
   print(path,flush=True)
if __name__=='__main__':
 for mode in sys.argv[1:]:
  assert mode in ['time','count']
  with ThreadPoolExecutor(4) as pool:list(pool.map(lane,range(4)))
