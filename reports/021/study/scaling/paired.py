"""Start in a fresh output directory. Compare the pivot stream with plain global QuickHull."""
from pathlib import Path
import concurrent.futures as cf,subprocess as sp,sys,os
d=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(exist_ok=True)
def run(job):
 n,w,s=job
 modes=['fresh','time']if s%2 else ['time','fresh']
 for m in modes:
  with (out/f'{n}-{w}-{s}-{m}.csv').open('w')as f:
   sp.run([d/('control'if m=='fresh'else 'one'),str(s),str(n),w,'7',m,'128','7'],check=True,stdout=f,env=dict(os.environ,LIMIT_US='0' if m=='fresh' else 'inf'))
 print(n,w,s,flush=True)
with cf.ThreadPoolExecutor(2)as pool:
 list(pool.map(run,[(n,w,s)for n in (1000000,100000,50000,10000)for w in ('circle','gaussian','disk')for s in range(12345,12348)]))
# Extend any insufficient control with a complete new run from zero.
for path in out.glob('*-fresh.csv'):
 n,w,s,_=path.name.split('-')
 def total(p):return sum(int(row.split(',')[10])for row in p.read_text().splitlines())
 if total(path)<=total(out/f'{n}-{w}-{s}-time.csv'):
  with path.open('w')as f:sp.run([d/'control',s,n,w,'7','fresh','128','7'],check=True,stdout=f,env=dict(os.environ,LIMIT_US='inf'))
