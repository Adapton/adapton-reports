"""Run from reports/022/study. Times in microseconds for native CSV and ms for exported curves."""
import csv,json,re,sys
from pathlib import Path
from statistics import median
from itertools import accumulate
from collections import defaultdict
def med(lines):
 return list(map(median,zip(*lines,strict=True)))
def data(n):
 s=Path(f'../../{n:03}/index.html').read_text()
 for m in re.finditer(r'\bdata\s*=\s*(?=[\[{])',s):
  try:yield json.JSONDecoder().raw_decode(s[m.end():])[0]
  except ValueError:pass
curves={}
def record(name,p,q,x=None,unit=1):
 if x is None:x=list(range(len(p)))
 assert len(x)==len(p)==len(q)
 wins=[i<j for i,j in zip(q,p)]
 first=next((i for i,v in zip(x,wins)if v),None)
 start=max((i for i,v in enumerate(wins)if not v),default=-1)+1
 sustained=x[start] if start<len(x)else None
 print(name,first,sustained,round(q[0]/p[0],2) if p[0] else '-',round(p[-1]/q[-1],2))
 curves[name]=dict(edits=x,plain_ms=[round(t/unit,6)for t in p],adapton_ms=[round(t/unit,6)for t in q],first=first,sustained=sustained)
def core(lines):
 runs=defaultdict(list)
 for line in lines:
  if line.startswith('TIME '):
   _,rewrite,inc,plain,_=map(str,line.split())
   runs['rename'].append(((float(rewrite)+float(plain))/1000,(float(rewrite)+float(inc))/1000))
  elif not line.startswith('OUT'):runs['other'].append(line)
 assert len(runs['rename'])==1212
 with open('core.csv','w')as out:
  out.writelines(runs['other'])
  for i in range(202):
   for j in range(2):
    csv.writer(out,lineterminator='\n').writerow(['r17' if i%2 else 'r8',i//2,str(bool(j)).lower(),*accumulate(x[j]for x in runs['rename'][6*i:6*i+6])])
if '--collect' in sys.argv:core(sys.stdin);sys.exit()
for file in ['core','dijkstra']:
 groups=defaultdict(lambda:[[],[]])
 for key,rep,m,*ts in csv.reader(open(file+'.csv')):
  if file=='dijkstra':key=file
  groups[key][m in ('true','time')].append(list(map(float,ts)))
 for k,(p,q)in groups.items():record(k,med(p),med(q),unit=1000)
paired=defaultdict(list)
for shape,seed,k,m,_,_,_,*ts in csv.reader(open('paired.csv')):
 assert len(ts)==129
 paired[shape,k,m,seed].append(list(accumulate(map(int,ts))))
assert len(paired)==36 and all(len(v)==3 for v in paired.values())
for shape in ['gaussian','disk','circle']:
 def line(k,m):return med(med(paired[shape,str(k),m,str(s)]) for s in range(12345,12348))
 for label,p,q in [('global',line(5,'fresh'),line(5,'time')),('local',line(7,'static'),line(7,'time')),('ordinary',line(5,'fresh'),line(7,'time'))]:record(shape+'-'+label,p,q,unit=1000)
a=next(data(12))['OCaml'][-1]
record('blocks',a['y']['Fresh'],a['y']['All'],a['x'])
b=list(data(17))[1]['large-1000']
def hz(k):return med(list(accumulate(t for t,_ in run))for run in b[k].values())
for k in ['direct','K4B5']:
 for base in ['fixed-fresh','fixed','DefStatics']:record(k+'-'+base,hz(base),hz(k))
c=next(data(18))
for k in ['4096-far-point','4096-far-rect','4096-far-object','1000000-scale-first','1000000-scale-long']:
 v=c[k]
 for base in ['scan','plainSide' if 'side'in v else 'plainSet']:
  record(k+'-'+base,v[base][0],v['side'if 'side'in v else 'setOnly'][0],[0,1,4,16,64,256,1024])
d=next(data(19))
for op in ['insert','remove','replace','swap','hot']:
 v=d['1000000-'+op+'-8']
 for base in ['rebuild','direct']:record(op+'-'+base,v[base][0],v['reuse'][0])
e,f,g,h=data(20)
for alg in ['A','B']:
 def line(m):return med(list(accumulate(v[alg+m][0]))for v in g['fork-8'].values())
 record(alg,line('F'),line('C'),unit=1000)
for k,v in list(e.items())[:4]:
 record(k,[v['5'][j][0]for j in [1,2]],[v['5'][j][2]for j in [1,2]],[0,128])
for op in ['pair','payload','shift']:
 def fifo(m):return next([float(r[i])for i in [4,7]]for r in f if r[:4]==[op,'7','5' if m=='tree' else '-1',m])
 record(op,fifo('fresh'),fifo('tree'),[0,16],1000)
Path('curves.json').write_text(json.dumps(curves,indent=1,ensure_ascii=False)+'\n')
