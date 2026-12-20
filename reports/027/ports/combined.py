"""Factorial Rust trial after build.py. BIN can point at an isolated build directory."""
import json,os,subprocess,shutil,statistics
from pathlib import Path
root=Path(os.environ.get('BIN','.')).resolve()
build=root/'build'
# Materialize the fork version of the driver using the exact previous transformation.
exec(Path('layout.py').read_text().split('subprocess.run(')[0])
lib=build/'src/level_tree.rs'
original=lib.read_text()
patch=Path('share.py').read_text()
def compile_variants(share):
 for direct in [False,True]:
  subprocess.run(['cargo','build','--release','--locked','--bin','trial','--bin','aligned']+(['--features','direct'] if direct else []),cwd=build,check=True)
  for binary,label in zip(['trial','aligned'],['share','both'] if share else ['original','fork']):
   shutil.copy(build/'target/release'/binary,root/(label+('-counts' if direct else '')))
compile_variants(False)
try:
 exec(patch[patch.index("p=build/"):patch.index("try:")]+patch[patch.index(' p.write_text'):patch.index(' subprocess.run')].lstrip())
 compile_variants(True)
finally:lib.write_text(original)
med=statistics.median
def cross(a,b):
 j=max((i for i in range(len(a)) if a[i]>=b[i]),default=-1)+1
 return j if j<len(a) else None
def run(c,mode):
 cmd=[root/(('original' if c=='fresh' else c)+('-counts' if mode=='count' else '')),'sort',str(n),str(k),str(seed),'fresh' if c=='fresh' else 'inc',mode]
 return subprocess.check_output(cmd,text=True)
clients=['fresh','original','fork','share','both']
seeds=[12345,12346,12347]
rows=[]
for n in [10000,50000]:
 for k in range(7,11):
  raw={c:[] for c in clients}
  for seed in seeds:
   for rep in range(3):
    offset=(seed+rep)%5
    for c in clients[offset:]+clients[:offset]:
     v=json.loads(run(c,'time'))
     assert len(v)==129 and sorted(v)==v
     raw[c].append(v)
  row=dict(n=n,k=k)
  curves={}
  for c in clients:
   curves[c]=[list(map(med,zip(*raw[c][j:j+3]))) for j in [0,3,6]]
   v=list(map(med,zip(*curves[c])))
   row[c]=dict(curve=v,median=med(y-x for r in raw[c] for x,y in zip(r,r[1:])))
   if c!='fresh':
    fresh=row['fresh']
    row[c].update(startup=v[0]/fresh['curve'][0],cross=cross(v,fresh['curve']),seeds=list(map(cross,curves[c],curves['fresh'])),perEdit=fresh['median']/row[c]['median'],speed=fresh['curve'][-1]/v[-1])
    print(n,k,c,row[c]['cross'],round(row[c]['perEdit'],2),round(row[c]['speed'],2),flush=True)
  rows.append(row)
  Path('combined.json').write_text(json.dumps(rows,separators=(',',':')))
for row in rows:
 n,k=row['n'],row['k']
 allcounts={}
 for c in clients[1:]:
  v=[]
  for seed in seeds:
   counts=[list(map(int,l.split())) for l in run(c,'count').splitlines()]
   assert len(counts)==129
   v.extend(counts[1:])
  allcounts[c]=v
  row[c].update(peaks=list(map(max,zip(*v))),worstMerge=[seeds[(i:=max(range(384),key=lambda i:v[i][-1]))//128],1+i%128])
 row['sameCounts']=[sum(a==b for a,b in zip(allcounts[x],allcounts[y])) for x,y in [('original','share'),('fork','both')]]
for row in rows:
 n,k=row['n'],row['k']
 for seed in seeds:
  for c in clients:run(c,'check')
 print('checked',n,k,row['sameCounts'],flush=True)
Path('combined.json').write_text(json.dumps(rows,separators=(',',':')))
