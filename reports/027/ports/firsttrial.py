"""With capbuild.py, plainbuild.sh, firstbuild.py and compact.py built, run time count check."""
from prefixtrial import fresh,n,seeds,root,cpus,ThreadPoolExecutor,os,sys,subprocess,Path,json
out=Path('first-samples')
out.mkdir(exist_ok=True)
clients=['plain','cap','first','compact']
def sample(k,lang,seed,client,mode):
 if client=='plain':return fresh(k,lang,seed,0,mode=='check')
 exe=root/(client+lang+('-count' if mode=='count' else ''))
 args=['sort',n,k,seed,'inc',mode] if lang=='rs' else [mode,'anchor',seed,'random',1,k,n]
 s=subprocess.check_output([exe,*map(str,args)],text=True,env=dict(os.environ,DEMAND='0'))
 if mode=='time':return json.loads(s) if lang=='rs' else list(map(int,s.split(',')[4:]))
 if mode=='check':return [int(l.split(',')[-1])for l in s.splitlines()]
 if lang=='rs':return [list(map(int,l.split())) for l in s.splitlines()]
 indices=[6,9,10,11,12,17]+([] if client=='cap' else [18,19])
 return [[int(l.split(',')[i])for i in indices] for l in s.splitlines()]
def lane(i):
 if len(cpus)>=6:os.sched_setaffinity(0,{cpus[i]})
 lang=['rs','ml'][i%2]
 k=8+i//2
 for seed in seeds:
  f=out/f'{mode}-{k}-{lang}-{seed}.json'
  if f.exists():continue
  if mode=='time':
   data={x:[] for x in clients}
   for rep in range(4):
    off=(seed+rep+i)%4
    for x in clients[off:]+clients[:off]:
     v=sample(k,lang,seed,x,mode)
     assert len(v)==129 and sorted(v)==v
     data[x].append(v)
  elif mode=='count':
   data={x:sample(k,lang,seed,x,mode)for x in clients[1:]}
   assert data['first']==data['compact']
  else:
   data=sample(k,lang,seed,'plain','check')
   assert len(data)==129
   for x in clients[1:]:
    v=sample(k,lang,seed,x,mode)
    assert v==data,(k,lang,seed,x,[(j,a,b)for j,(a,b)in enumerate(zip(v,data)) if a!=b][:5])
  f.write_text(json.dumps(data,separators=(',',':')))
  print(f,flush=True)
if __name__=='__main__':
 for mode in sys.argv[1:]:
  with ThreadPoolExecutor(6) as pool:list(pool.map(lane,range(6)))
