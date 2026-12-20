"""Summarize the paired guarded/fused runs without rounding before comparison."""
import csv,json,math,re,statistics as st
from pathlib import Path
from collections import defaultdict
root=Path(__file__).parent
def read(name):
 with (root/('construction-'+name+'.csv')).open() as f:yield from csv.reader(f)
seeds=[12345,12346,12347]
def median(cs):return list(map(st.median,zip(*cs)))
def leads(plain,inc):
 wins=[i for i,(x,y) in enumerate(zip(plain,inc)) if y<x]
 last=max([i for i,(x,y) in enumerate(zip(plain,inc)) if y>=x],default=-1)
 return [wins[0] if wins else None,last+1 if last<128 else None]
def timing():
 runs=defaultdict(dict)
 for n,k,s,r,v,*cs in read('time'):
  key=int(n),int(k),int(s),v
  t=list(map(int,cs))
  assert len(t)==129 and t==sorted(t) and r not in runs[key]
  runs[key][r]=t
 assert all(len(d)==4 for d in runs.values())
 for n,k in sorted({a[:2]for a in runs}):
  paired=[[median(runs[n,k,s,v].values()) for v in ('false','true')] for s in seeds]
  f,a=[median(cs) for cs in zip(*paired)]
  yield dict(n=n,k=k,plain=f,fused=a,seed=[leads(*p) for p in paired],cross=leads(f,a),startup=a[0]/f[0],ratios=[f[i]/a[i]for i in (8,32,128)])
def stats(rs):
 def triple(c):
  a=sorted(c)
  return [st.median(a),a[math.ceil(.95*len(a))-1],max(a)]
 return list(map(triple,zip(*(r[3:] for r in rs))))
def analyze():
 cases=list(timing())
 assert len(cases)==20
 checks={}
 for line in (root/'construction-check.txt').read_text().splitlines():
  n,k,s,id,nin,imax,nout,omax=map(int,re.findall('[0-9]+',line))
  checks[n,k,s]=[id,nin,imax,nout,omax]
 assert len(checks)==60
 work=defaultdict(list)
 for row in read('count'):
  n,k,s,i,id,*vals=map(int,row)
  assert len(vals)==7
  work[n,k,s].append([s,i,id,*vals])
 assert len(work)==60
 for case in cases:
  n,k=case['n'],case['k']
  rs=[]
  for s in seeds:
   r=work[n,k,s]
   assert [x[1]for x in r]==list(range(129))
   assert r[1][2]==checks[n,k,s][0]
   assert len(set(x[2] for x in r[1::2]))==64
   assert all(x[2]==y[2]for x,y in zip(r[1::2],r[2::2]))
   rs+=r[1:]
  case.update(layout=[checks[n,k,s][1:] for s in seeds],remove=stats(rs[::2]),restore=stats(rs[1::2]))
  case['worst']=[max(rs,key=lambda r:r[j+3]) for j in range(7)]
  print(n,k,round(case['startup'],2),case['cross'],[s[-1] for s in case['seed']],*[round(r,2) for r in case['ratios']], [w[3+j] for j,w in enumerate(case['worst'])])
 targets=defaultdict(list)
 for line in read('marked'):
  n,k,s,i,id,*vals=map(int,line)
  assert k==9 and len(vals)==7
  targets[n,s].append([s,i,id,*vals])
 assert len((root/'construction-marked-check.txt').read_text().splitlines())==9
 for case in cases:
  if case['k']!=9:continue
  n=case['n']
  edits=[]
  for s in seeds:
   r=targets[n,s]
   assert [x[1] for x in r]==list(range(len(r))) and len(r)%2
   assert all(x[2]==y[2] for x,y in zip(r[1::2],r[2::2]))
   assert r[0][3:]==work[n,9,s][0][3:]
   edits+=r[1:]
  case['stress']=dict(pairs=len(edits)//2,remove=stats(edits[::2]),restore=stats(edits[1::2]),worst=[max(edits,key=lambda r:r[j+3]) for j in range(7)])
 (root/'construction.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
if __name__=='__main__':analyze()
