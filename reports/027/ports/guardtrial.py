"""After guardbuild.py, capbuild.py and plainbuild.sh run time count check."""
from prefixtrial import fresh,n,seeds,root,cpus,ThreadPoolExecutor,os,sys,subprocess,Path,json
out=Path('guard-samples')
out.mkdir(exist_ok=True)
ranks=[10,25,50]
clients=['fresh','stream','filter']
def sample(k,lang,seed,p,client,mode):
 if client=='fresh':return fresh(k,lang,seed,p,mode=='check')
 exe=root/(('cap' if client=='stream' else 'guard')+lang+('-count' if mode=='count' else ''))
 args=['sort',n,k,seed,'inc',mode] if lang=='rs' else [mode,'anchor',seed,'random',1,k,n]
 s=subprocess.check_output([exe,*map(str,args)],text=True,env=dict(os.environ,DEMAND=str(300+p)))
 if mode=='time':return json.loads(s) if lang=='rs' else list(map(int,s.split(',')[4:]))
 if mode=='check':return [list(map(int,l.split(','))) for l in s.splitlines()]
 if lang=='rs':return [list(map(int,l.split())) for l in s.splitlines()]
 indices=[6,9,10,11,12,17]+([] if client=='stream' else [18,19,20])
 return [[int(l.split(',')[i])for i in indices] for l in s.splitlines()]
def lane(i):
 if len(cpus)>=9:os.sched_setaffinity(0,{cpus[i]})
 lang='rs' if i<3 else 'ml'
 k=8+i%3
 for seed in seeds if i<3 else seeds[(i-3)//3::2]:
  for p in ranks:
   f=out/f'{mode}-{k}-{lang}-{seed}-{p}.json'
   if f.exists():continue
   if mode=='time':
    data={x:[] for x in clients}
    for rep in range(3):
     off=(seed+rep+i)%3
     for x in clients[off:]+clients[:off]:
      v=sample(k,lang,seed,p,x,mode)
      assert len(v)==129 and sorted(v)==v
      data[x].append(v)
   elif mode=='count':
    data={x:sample(k,lang,seed,p,x,mode)for x in clients[1:]}
   else:
    data=sample(k,lang,seed,p,'filter',mode)
    assert len(data)==129
    if lang=='rs':
     assert data==sample(k,lang,seed,p,'stream',mode)
     assert [v[-1]for v in data]==fresh(k,lang,seed,p,True)
   f.write_text(json.dumps(data,separators=(',',':')))
   print(f,flush=True)
if __name__=='__main__':
 for mode in sys.argv[1:]:
  with ThreadPoolExecutor(9) as pool:list(pool.map(lane,range(9)))
