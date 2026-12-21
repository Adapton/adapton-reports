"""Check the instrumented consumers and record live final-stream items beyond the returned prefix."""
import subprocess,os,json,statistics,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(os.getenv('BIN','.')).resolve()
def check(key):
 lang,n,k,d,seed=key
 args=['sort',n,k,seed,'inc','check'] if lang=='rs' else ['check','anchor',seed,'random',1,k,n]
 lines=subprocess.check_output([root/('probe'+lang),*map(str,args)],text=True,env=dict(os.environ,DEMAND=str(d)))
 return [list(map(int,line.split(','))) for line in lines.splitlines()]
def group(key):
 n,k,seed=key
 ref=None
 queries={}
 for d in [100]+[100*i+p for p in [10,25,50] for i in range(1,6)]:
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
   reach=m if d<200 else rank+surplus
   assert m<=reach<=n
   end=m
   for x in full[len(chunks):]:
    if end==reach:break
    end+=x
   assert end==reach
   sizes.append(m);extra.append(reach-m)
  queries[d]=(sizes,extra)
  assert sizes==queries[100+d%100][0]
 print('checked',key,flush=True)
 return key,queries
if __name__=='__main__':
 with ThreadPoolExecutor(int(os.getenv('JOBS','6'))) as pool:
  groups=dict(pool.map(group,[(n,k,seed) for n in (10000,50000) for k in (8,9) for seed in (12345,12346,12347)]))
 rows=json.loads(Path('caps.json').read_text())
 assert len(rows)==120 and 'peaks' in rows[-1]
 for r in rows:
  n,k,d=r['n'],r['k'],r['d']
  cases=[groups[n,k,seed][d] for seed in (12345,12346,12347)]
  lengths=sum([v[0] for v in cases],[]);extra=sum([v[1] for v in cases],[])
  r.update(initial=[v[0][0] for v in cases],lengths=[min(lengths),max(lengths)],short=0,
           look=[statistics.median(extra),max(extra)],full=sum(x+y==n for x,y in zip(lengths,extra)),
           seedMax=[max(v[1]) for v in cases])
 Path('caps.json').write_text(json.dumps(rows,separators=(',',':')))
