"""Rebuild scale.json from a scale-data directory or the published ZIP."""
from construction import *
import sys, zipfile
archive=root/'scale-data.zip'
source=Path(sys.argv[1]) if len(sys.argv)>1 else None
data={}
def get(name):
 if name not in data:
  if source:data[name]=(source/name).read_text()
  else:
   with zipfile.ZipFile(archive) as z:data[name]=z.read(name).decode()
 return data[name].splitlines()
def rows(name):
 return [list(map(int,line))for line in csv.reader(get(name))]
def prefix(n):return 'small/' if n==100000 else '' if n==1000000 else f'{n}/'
def counters(files,ext,n):
 edits=[]
 for seed,path in zip(seeds,files):
  r=rows(path+ext)
  expected=64 if ext=='.count' else sum(1 for v in rows('uniform-12345.marked')[1::2] if v[4]<n)
  assert len(r)==1+2*expected
  assert all(v[:4]==[n,9,seed,i] and len(v)==12 for i,v in enumerate(r))
  ids=[v[4]for v in r[1::2]]
  assert len(set(ids))==expected and ids==[v[4]for v in r[2::2]]
  if ext=='.marked':
   assert ids==sorted(ids) and r[0]==rows(path+'.count')[0]
  edits.extend(v[2:]for v in r[1:])
 return dict(pairs=len(edits)//2,remove=stats(edits[::2]),restore=stats(edits[1::2]),worst=[max(edits,key=lambda r:r[j+3]) for j in range(7)])
def depth(n,d):
 hist=[x for x in rows(('' if n in [100000,1000000]else prefix(n))+d+'.depth') if x[0]==n]
 assert sorted(r[1]for r in hist)==seeds and all(sum(r[2:])==n for r in hist)
 return sum(sum(i*v for i,v in enumerate(r[2:]))for r in hist)/(3*n)
def analyze_scale(n,d):
 files=[prefix(n)+d+'-'+str(s) for s in seeds]
 r=dict(n=n,k=9,distribution=d,depth=depth(n,d),**counters(files,'.count',n),stress=counters(files,'.marked',n))
 layout=[]
 paired=[]
 trials=[]
 for s,path in zip(seeds,files):
  for mode,ext in [('.check','.count'),('.stress','.marked')]:
   line,=get(path+mode)
   h=list(map(int,re.findall('[0-9]+',line)))
   assert h[:4]==[n,9,s,rows(path+ext)[1][4]] and len(h)==8
   if mode=='.check':layout.append(h[4:])
   else:assert h[4:]==layout[-1]
  runs=defaultdict(dict)
  for nn,k,seed,rep,inc,*xs in csv.reader(get(path+'.time')):
   assert (int(nn),int(k),int(seed))==(n,9,s)
   a=list(map(int,xs))
   assert len(a)==129 and a==sorted(a) and rep not in runs[inc]
   runs[inc][rep]=a
  assert all(len(runs[x])==4 for x in ('false','true'))
  trials.extend(leads(runs['false'][i],runs['true'][i])[1] for i in sorted(runs['false']))
  paired.append([median(runs[x].values())for x in ('false','true')])
 f,a=[median(c)for c in zip(*paired)]
 r.update(trials=trials,layout=layout,plain=f,fused=a,seed=[leads(*p) for p in paired],cross=leads(f,a),startup=a[0]/f[0],ratios=[f[i]/a[i] for i in (8,32,128)])
 return r
if __name__=='__main__':
 sizes=[200000,300000,500000,1000000]
 cases=[analyze_scale(100000,'clustered')]+[analyze_scale(n,d) for n in sizes for d in ['uniform','clustered']]
 for s in seeds:
  for ext in ['.count','.marked']:
   for n in sizes:
    assert [v[4]for v in rows(prefix(n)+f'uniform-{s}'+ext)]==[v[4]for v in rows(prefix(n)+f'clustered-{s}'+ext)]
   assert [v[4]for v in rows(f'small/clustered-{s}'+ext)]==[int(v[4])for v in read(ext[1:])if v[:3]==['100000','9',str(s)]]
 for ext in ['.count','.marked']:
  diffs=[]
  for s in seeds:
   x,y=[rows(f'{d}-{s}'+ext)[1:]for d in ('uniform','clustered')]
   for a,b in zip(x,y):
    assert a[5]==b[5] and a[8]==b[8]
    diffs.append(b[9]-a[9])
  print(ext,'paired actions, more misses, median difference',len(diffs),sum(x>0 for x in diffs),st.median(diffs))
 for r in cases:
  print(r['n'],r['distribution'],r['startup'],r['cross'],r['seed'],r['ratios'],r['depth'])
  for c in [r,r['stress']]:print([v[i+3] for i,v in enumerate(c['worst'])])
 print('100K uniform depth',depth(100000,'uniform'))
 if source:
  with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
   for name,body in sorted(data.items()):z.writestr(name,body)
 (root/'scale.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
