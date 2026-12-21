"""After sizebuild.py run python3 sizes.py time counts check. Codes 110/125/150 carry rank, 210/225/250 cache counts."""
from pathlib import Path
import sys,os,json,statistics,subprocess
root=Path(os.getenv('BIN','.')).resolve()
med=statistics.median
def cross(a,b):
 j=max((i for i in range(129) if a[i]>=b[i]),default=-1)+1
 return j if j<129 else None
def run(d,mode):
 fresh=d==-1
 exe=root/("size"+lang+('-count' if mode=='count' else ''))
 args=['sort',n,k,seed,'fresh' if fresh else 'inc',mode] if lang=='rs' else [mode,'fresh' if fresh else 'anchor',seed,'random',1,k,n]
 s=subprocess.check_output([exe,*map(str,args)],text=True,env=dict(os.environ,DEMAND=str(100 if fresh else d)))
 if mode=='time':return json.loads(s) if lang=='rs' else list(map(int,s.split(',')[4:]))
 if mode=='check':return [list(map(int,row.split(","))) for row in s.splitlines()]
 if lang=='rs':return [list(map(int,row.split())) for row in s.splitlines()]
 return [[int(row.split(',')[i])for i in (6,9,10,11,12,17)] for row in s.splitlines()]
seeds=[12345,12346,12347]
levels=[-1,110,210,125,225,150,250]
if 'time' in sys.argv:
 rows=[]
 for n in [10000,50000]:
  for k in [8,9]:
   for lang in ['rs','ml']:
    raw={d:[] for d in levels}
    for seed in seeds:
     for rep in range(3):
      off=(seed+2*rep)%len(levels)
      for d in levels[off:]+levels[:off]:
       v=run(d,'time')
       assert len(v)==129 and sorted(v)==v
       raw[d].append(v)
    by={d:[list(map(med,zip(*v[j:j+3])))for j in [0,3,6]] for d,v in raw.items()}
    curves={d:list(map(med,zip(*a))) for d,a in by.items()}
    typical={d:med(y-x for r in v for x,y in zip(r,r[1:])) for d,v in raw.items()}
    for d in levels[1:]:
     a,b=curves[d],curves[-1]
     row=dict(lang=lang,n=n,k=k,d=d,a=a,b=b,cross=cross(a,b),seeds=list(map(cross,by[d],by[-1])),perEdit=typical[-1]/typical[d],fresh=typical[-1],repair=typical[d])
     rows.append(row)
     print(lang,n,k,d,row['cross'],round(row['perEdit'],2),flush=True)
    Path('sizes.json').write_text(json.dumps(rows,separators=(',',':')))
else:
 rows=json.loads(Path('sizes.json').read_text())
if 'counts' in sys.argv:
 matches={}
 for r in rows:
  lang,n,k,d=(r[x] for x in ('lang','n','k','d'))
  vals=[]
  for seed in seeds:
   v=run(d,'count')
   assert len(v)==129
   vals.extend(v[1:])
  key=n,k,d
  if lang=='rs':matches[key]=vals
  else:assert matches[key]==vals
  if n==50000 and k==8 and d%100==50:r['edit43']=vals[256+42]
  r['typicalCounts']=list(map(med,zip(*vals)))
  r['peaks']=list(map(max,zip(*vals)))
 Path('sizes.json').write_text(json.dumps(rows,separators=(',',':')))
if 'check' in sys.argv:
 from concurrent.futures import ThreadPoolExecutor
 def check(args):
  lang,n,k,d,seed=args
  exe=root/("size"+lang)
  cmd=['sort',n,k,seed,'inc','check'] if lang=='rs' else ['check','anchor',seed,'random',1,k,n]
  s=subprocess.check_output([exe,*map(str,cmd)],text=True,env=dict(os.environ,DEMAND=str(d)))
  return [list(map(int,row.split(','))) for row in s.splitlines()]
 with ThreadPoolExecutor(5) as pool:
  checks={(l,n,k,d,seed):pool.submit(check,(l,n,k,d,seed)) for n in (10000,50000) for k in (8,9) for seed in seeds for d in [100,*levels[1:]] for l in ('ml','rs')}
 full={}
 for r in rows:
  lang,n,k,d=(r[x] for x in ('lang','n','k','d'))
  target=n*(d%100)//100
  initial=[];lengths=[]
  for seed in seeds:
   key=lang,n,k,seed
   if key not in full:full[key]=checks[lang,n,k,100,seed].result()
   v=checks[lang,n,k,d,seed].result()
   assert v==checks[lang,n,k,100+d%100,seed].result()
   assert len(v)==len(full[key])==129
   for i,(chunks,ref) in enumerate(zip(v,full[key])):
    assert ref[-1]==sum(ref[:-1])==n and chunks[-1]==sum(chunks[:-1])
    assert chunks[:-1]==ref[:len(chunks)-1],(key,d,i)
    if d>100:assert chunks[-1]-chunks[-2]<target<=chunks[-1],(key,d,i,chunks[-3:])
    lengths.append(chunks[-1])
   initial.append(v[0][-1])
  r.update(initial=initial,lengths=[min(lengths),max(lengths)],short=sum(x<target for x in lengths))
  if lang=='rs':r['_lengths']=lengths
  else:
   twin=next(t for t in rows if t['lang']=='rs' and (t['n'],t['k'],t['d'])==(n,k,d))
   assert lengths==twin.pop('_lengths')
  print('verified',lang,n,k,d,r['lengths'],r['short'],flush=True)
 Path('sizes.json').write_text(json.dumps(rows,separators=(',',':')))
