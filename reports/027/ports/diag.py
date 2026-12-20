from pathlib import Path
exec(Path('ranks.py').read_text().split("if 'time'")[0])
from concurrent.futures import ThreadPoolExecutor
def sets(args):
 n,k,d,lang=args
 def one(seed):
  cmd=['sort',n,k,seed,'inc','count'] if lang=='rs' else ['count','anchor',seed,'random',1,k,n]
  lines=subprocess.check_output([root/('rank'+lang+'-count'),*map(str,cmd)],env=dict(os.environ,DEMAND=str(d)),text=True).splitlines()[1:]
  return [list(map(int,v.split())) if lang=='rs' else [int(v.split(',')[j])for j in (6,9,10,11,12,17)] for v in lines]
 return args,sum(map(one,seeds),[])
with ThreadPoolExecutor(3) as pool:
 out=dict(pool.map(sets,[(n,k,d,l) for n in (10000,50000) for k in (8,9) for d in levels[1:] for l in ('rs','ml')]))
for (n,k,d,l),vals in out.items():
 if l=='rs':
  assert len(vals)==384 and vals==out[n,k,d,'ml']
  print(n,k,d,'equal',sum(v==w for v,w in zip(vals,out[n,k,d,'ml'])),'peak',list(map(max,zip(*vals))),'med',list(map(med,zip(*vals))))
# Match the actual edited slot and key recorded by the OCaml driver.
import bisect
def nxt(x):return ((x*48271)&0xffffffff)%0x7fffffff
n,k,d=50000,8,150
examples=[]
for i,seed in enumerate(seeds):
 s=seed
 a=[]
 for slot in range(n):
  s=nxt(s)
  a.append((s%(137*n),slot))
 tree=sorted(a)
 lines=subprocess.check_output([root/'rankml-count','count','anchor',str(seed),'random','1',str(k),str(n)],env=dict(os.environ,DEMAND=str(d)),text=True).splitlines()
 for j,line in enumerate(lines[1:]):
  edit,slot,value=map(int,line.split(',')[3:6])
  old=bisect.bisect_left(tree,a[slot])
  assert tree.pop(old)==a[slot]
  a[slot]=(value,slot)
  new=bisect.bisect_left(tree,a[slot])
  tree.insert(new,a[slot])
  distance=abs(min(old,25000)-min(new,25000))
  examples.append([seed,edit,old+1,new+1,distance,*out[n,k,d,'ml'][i*128+j]])
for lo,hi in [(0,0),(1,999),(1000,12499),(12500,25000)]:
 group=[r for r in examples if lo<=r[4]<=hi]
 print(lo,hi,len(group),list(map(med,zip(*group)))[5:])
print('worst misses',max(examples,key=lambda r:r[7]))
Path('movement.json').write_text(json.dumps(examples,separators=(',',':')))
