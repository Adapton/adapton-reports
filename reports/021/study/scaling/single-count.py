import sys,subprocess as sp,concurrent.futures as cf
from pathlib import Path
d=Path(sys.argv[1])
def run(t):
 n,w,s,m=t
 path=d/f'{n}-{w}-{s}-{m}.csv'
 if path.exists()and len(path.read_text().splitlines())==129:return
 with path.open('w')as f:sp.run([Path(sys.argv[1]).parent/'bin'/('meas' if m=='counts' else 'one'),str(s),str(n),w,'7',m,'128','7'],stdout=f,check=True)
 print(*t,flush=True)
with cf.ThreadPoolExecutor(int(sys.argv[2]))as pool:
 list(pool.map(run,[(n,w,s,m)for m in sys.argv[3:]for n in (1000000,100000,50000,10000) for w in ('circle','disk','gaussian')for s in range(12345,12348)]))
