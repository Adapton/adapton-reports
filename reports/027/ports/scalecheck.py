"""Run after timings. Compare both implementations to the full stream at every edit."""
from scale import seeds,policies,work
from capcheck import check
import json,os
from concurrent.futures import ThreadPoolExecutor
def group(key):
 n,k,seed=key
 path=work/f'check-{n}-{k}-{seed}.json'
 if path.exists():return
 ref=None
 queries={}
 for d in [100,*policies]:
  data=check(('rs',n,k,d,seed))
  assert data==check(('ml',n,k,d,seed)),(key,d)
  assert len(data)==129
  if d==100:
   ref=[x[1:-1] for x in data]
   assert all(sum(x)==n for x in ref)
   continue
  rank=n*(d%100)//100
  sizes=[];extra=[]
  for i,(profile,full) in enumerate(zip(data,ref)):
   surplus,*chunks,m=profile
   assert sum(chunks)==m and chunks==full[:len(chunks)] and m-chunks[-1]<rank<=m
   reach=rank+surplus
   assert m<=reach<=n
   end=m
   for x in full[len(chunks):]:
    if end==reach:break
    end+=x
   assert end==reach
   sizes.append(m);extra.append(reach-m)
  queries[d]=(sizes,extra)
  assert sizes==queries[300+d%100][0]
 print('checked',key,flush=True)
 path.write_text(json.dumps(queries))
if __name__=='__main__':
 with ThreadPoolExecutor(int(os.getenv('JOBS','6'))) as pool:
  list(pool.map(group,[(n,k,seed) for n in (50000,100000) for k in (8,9) for seed in seeds]))
