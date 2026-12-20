import csv,sys,json
from statistics import median
from pathlib import Path
from itertools import accumulate
fields='gets forces signals checks reruns misses readers puts tournament filter'.split()
if len(sys.argv)>1:
 pairs,counts=map(Path,sys.argv[1:])
 out={}
 assert Path('single-check.csv').read_bytes()==Path('checked.csv').read_bytes()
 for n,w,s,h,checked in csv.reader(open('single-check.csv')):
  def read(d,m):
   return [list(map(int,x[4:])) for x in csv.reader(open(d/f'{n}-{w}-{s}-{m}.csv'))]
  t,c,p=read(pairs,'time'),read(counts,'counts'),read(pairs,'fresh')
  assert len(t)==len(c)==int(checked)==129 and len(p) in (9,129)
  ids=[r[5] for r in t[1::2]]
  assert ids==[r[5] for r in t[2::2]]and len(set(ids))==64
  for a in c,p:assert all(i[4:6]==j[4:6] for i,j in zip(a,t))
  out.setdefault(n+'-'+w,[]).append(dict(seed=int(s),hull=int(h),tree=t[0][:3],ids=ids,plain=[r[6]for r in p],inc=[r[6]for r in t],counts=[r[7:]for r in c]))
 Path('single.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
summary={}
for key,rows in json.loads(Path('single.json').read_text()).items():
 def med(k):return [median(a)for a in zip(*(accumulate(r[k])for r in rows))]
 def lead(a,b):
  assert b[-1]>a[-1] or len(b)==129,(key,b[-1],a[-1])
  return max((j for j,(x,y)in enumerate(zip(a,b))if x>=y),default=-1)+1
 a,b=med('inc'),med('plain')
 z=summary[key]=dict(first=next(j for j,(x,y)in enumerate(zip(a,b))if x<y),sustained=lead(a,b),seeds=[lead(list(accumulate(r['inc'])),list(accumulate(r['plain']))) for r in rows],overhead=round(a[0]/b[0],3),speedup8=round(b[8]/a[8],2),inc128_us=a[128],inc0_us=a[0],pairs=sum(x[2]>0 for r in rows for x in r['counts'][1::2]))
 for name,rg in [('remove',range(1,129,2)),('restore',range(2,129,2)),('both',range(1,129))]:
  z[name]={}
  for i,m in enumerate(fields):
   data=[(r['counts'][j][i],r['seed'],j,r['ids'][(j-1)//2])for r in rows for j in rg]
   z[name][m]=[median(x[0]for x in data),*max(data,key=lambda x:x[0])]
 print(key,*list(z.values())[:5],z['pairs'],[z['both'][k][1]for k in ['signals','reruns','misses','filter']])
Path('single-summary.json').write_text(json.dumps(summary,indent=1)+'\n')
