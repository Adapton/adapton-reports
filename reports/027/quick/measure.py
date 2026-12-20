"""Matched full-demand trial. Build prefix.py and quick/build.py first."""
from pathlib import Path
import os,statistics,json,subprocess
root=Path(os.getenv('BIN','../ports')).resolve()
med=statistics.median
def cross(a,b):
 j=max((i for i in range(129) if a[i]>=b[i]),default=-1)+1
 return j if j<129 else None
def run(c,mode):
 exe=root/(('q' if c=='quick' else '')+lang+('-count' if mode=='count' else ''))
 args=['sort',n,k,seed,'fresh' if c=='fresh' else 'inc',mode] if lang=='rs' else [mode,'fresh' if c=='fresh' else 'anchor',seed,'random',1,k,n]
 s=subprocess.check_output([exe,*map(str,args)],text=True,env=dict(os.environ,DEMAND='100'))
 if mode=='time':return json.loads(s) if lang=='rs' else list(map(int,s.split(',')[4:]))
 if mode=='check':return
 if lang=='rs':return [list(map(int,row.split())) for row in s.splitlines()]
 return [[int(row.split(',')[i])for i in (6,9,10,11,12,17)] for row in s.splitlines()]
seeds=[12345,12346,12347]
clients=['fresh','quick','merge']
rows=[]
for n in [10000,50000]:
 for k in [9,10]:
  for lang in ['rs','ml']:
   raw={c:[] for c in clients}
   for seed in seeds:
    for rep in range(3):
     off=(seed+rep)%3
     for c in clients[off:]+clients[:off]:
      v=run(c,'time')
      assert len(v)==129 and sorted(v)==v
      raw[c].append(v)
   by={c:[list(map(med,zip(*v[j:j+3])))for j in [0,3,6]] for c,v in raw.items()}
   curves={c:list(map(med,zip(*a))) for c,a in by.items()}
   typical={c:med(y-x for r in v for x,y in zip(r,r[1:])) for c,v in raw.items()}
   for c in clients[1:]:
    a,b=curves[c],curves['fresh']
    row=dict(lang=lang,n=n,k=k,algorithm=c,a=a,b=b,cross=cross(a,b),seeds=list(map(cross,by[c],by['fresh'])),perEdit=typical['fresh']/typical[c],fresh=typical['fresh'],repair=typical[c])
    rows.append(row)
    print(lang,n,k,c,row['cross'],round(row['perEdit'],2),round(a[0]/b[0],2),round(b[-1]/a[-1],2),flush=True)
   Path('trial.json').write_text(json.dumps(rows,separators=(',',':')))
for r in rows:
 lang,n,k,c=(r[x] for x in ('lang','n','k','algorithm'))
 vals=[];initial=[]
 for seed in seeds:
  v=run(c,'count')
  assert len(v)==129
  vals.extend(v[1:]);initial.append(v[0])
 r['peaks']=list(map(max,zip(*vals)))
 r['initialCounts']=initial
 r['medianCounts']=list(map(med,zip(*vals)))
 print('peak',lang,n,k,c,r['peaks'],flush=True)
Path('trial.json').write_text(json.dumps(rows,separators=(',',':')))
for r in rows:
 lang,n,k,c=(r[x] for x in ('lang','n','k','algorithm'))
 if c=='quick':
  for seed in seeds:run(c,'check')
  print('checked',lang,n,k,flush=True)
