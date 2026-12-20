"""Package each peak's raw records or rebuild the explorer from the archives."""
import csv,io,json,sys,zipfile
from pathlib import Path
from statistics import median as med,geometric_mean
from collections import defaultdict
base=Path(__file__).parent
peaks=[5,9,17,33,65,129,257,513,1025]
seeds=[12345,12346,12347]
reps=['absolute_coord','relative_coord']
ops=['build']+['open','add','remove','close','add','remove']*64
strip=[i for i,v in enumerate(ops) if v in ('open','close')]
point=[i for i,v in enumerate(ops) if v in ('add','remove')]
def archive(p):return base/f'tune-{p}.zip'
def package():
 for p in peaks:
  print('packing',p,flush=True)
  with zipfile.ZipFile(archive(p),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
   for mode in ['time','count','local','rewrite','check']:
    with (base/f'tune-{mode}.csv').open() as f,z.open(mode+'.csv','w') as out:
     from itertools import islice
     n=132*dict(time=6,check=1).get(mode,385)
     for row in csv.reader(islice(f,peaks.index(p)*n,(peaks.index(p)+1)*n)):
      assert int(row[1])==p
      if mode=='time':
       c=list(map(int,row[6:]))
       assert len(c)==385 and c==sorted(c)
       row=row[:6]+[str(y-x) for x,y in zip([0]+c,c)]
      out.write((','.join(row)+'\n').encode())
def rows(z,name):
 with z.open(name+'.csv') as f:
  for a,p,k,s,r,v,*data in csv.reader(io.TextIOWrapper(f)):
   assert archive(int(p)).name==Path(z.filename).name
   yield (int(k),v,int(a),int(s)),int(r),data
def summary(curves):
 return [sum(curves)/1000,curves[0]/1000,sum(curves[i] for i in strip)/128,sum(curves[i] for i in point)/256]
def aggregate(z):
 times=defaultdict(dict)
 dcg={};work={};chunks={};verified=set()
 for key,r,row in rows(z,'time'):
  assert r not in times[key] and len(row)==385
  times[key][r]=summary(list(map(int,row)))
 for key,r,row in rows(z,'check'):
  assert r==1 and row==['385'] and key not in verified
  verified.add(key)
 assert len(times)==132 and set(times)==verified
 for key,r,row in rows(z,'count'):
  i=int(row[0])
  assert r==1 and ops[i]==row[1] and (key,i) not in dcg and len(row)==9
  dcg[key,i]=list(map(int,row[2:]))
 for key,r,row in rows(z,'local'):
  i,enc,branches,probes,n,size,mx=map(int,row)
  assert size==peak-1+(i%6 in (1,2,3)) and r==1 and (key,i) not in work
  work[key,i]=[enc,branches,probes,branches+probes]
  ch=n,size,mx
  t=key[2],key[3],i
  assert chunks.setdefault(t,ch)==ch
 rewrite=set()
 for key,r,row in rows(z,'rewrite'):
  i,split,merge=map(int,row)
  assert r==1 and (key,i) not in rewrite
  rewrite.add((key,i))
  work[key,i].extend([split,merge,split+merge])
 assert len(dcg)==len(work)==len(rewrite)==132*385
 layouts=[]
 for a in range(11):
  sample=[chunks[a,s,i] for s in seeds for i in range(385)]
  total=sum(n for n,size,mx in sample)
  if a:assert all(chunks[a,s,i][0]<=chunks[a-1,s,i][0] for s in seeds for i in range(385))
  layouts.append([round(sum(size for n,size,mx in sample)/total,3),max(mx for n,size,mx in sample),total])
 out={'chunks':layouts}
 for k in (8,9):
  out[k]={}
  for v in reps:
   group=out[k][v]=[]
   for a in range(11):
    keys=[(k,v,a,s) for s in seeds]
    assert all(set(times[t])==set(range(1,7)) for t in keys)
    seed=[[med(q) for q in zip(*times[t].values())] for t in keys]
    cpu=[round(med(q),5) for q in zip(*seed)]
    for t in keys:
     ref=k,v,4,t[-1]
     for i in range(385):
      assert dcg[t,i]==dcg[ref,i] and work[t,i][0]==work[ref,i][0]
      if a and layouts[a][-1]==layouts[a-1][-1]:assert work[t,i][:4]==work[(k,v,a-1,t[-1]),i][:4]
    def counts(idx):
     cols=zip(*(dcg[t,i]+work[t,i] for t in keys for i in idx))
     return [[med(c),max(c)] for c in cols]
    sums=[[sum(c) for c in zip(*(dcg[t,i]+work[t,i] for i in range(385)))] for t in keys]
    group.append(dict(cpu=cpu,seeds=[round(q[0],5) for q in seed],strip=counts(strip),point=counts(point),total=[med(q) for q in zip(*sums)]))
 return out
if __name__=='__main__':
 if '--pack' in sys.argv:package()
 data={}
 for peak in peaks:
  with zipfile.ZipFile(archive(peak)) as z:data[peak]=aggregate(z)
 (base/'tune.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
 for k in [8,9]:
  for v in reps:
   print(k,v)
   for p,d in data.items():
    t=[x['cpu'][0] for x in d[k][v]]
    print(p,t.index(min(t)),round(min(t),2),[i for i,y in enumerate(t) if y<=min(t)*1.05])
 for sel in [peaks,peaks[-3:]]:
  for a in range(11):
   ratios=[d[k][v][a]['cpu'][0]/min(x['cpu'][0] for x in d[k][v]) for p,d in data.items() if p in sel for k in (8,9) for v in reps]
   print(len(sel),a,round(geometric_mean(ratios),3),round(max(ratios),3),sum(r<=1.05 for r in ratios))
