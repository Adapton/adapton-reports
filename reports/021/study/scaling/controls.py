from pathlib import Path
import subprocess,sys,time,concurrent.futures as cf,os
d=Path(sys.argv[1])
def run(t):
 n,w,s,m=t
 path=d/f'{n}-{w}-{s}-{m}.csv'
 limit='inf'
 if n>=100000:
  full=list((d/f'{n}-{w}-{ss}-time.csv')for ss in range(12345,12348))
  while min(len(f.read_text().splitlines()) for f in full)<129:time.sleep(2)
  limit=str(max(sum(int(x.split(',')[10]) for x in f.read_text().splitlines())for f in full))
 with path.open('w')as f:subprocess.run([sys.argv[2]+'/bench',str(s),str(n),w,'7',m,'128','7'],stdout=f,check=True,env=dict(os.environ,LIMIT_US=limit))
 print(*t,flush=True)
with cf.ThreadPoolExecutor(int(sys.argv[3]))as pool:
 list(pool.map(run,[(n,w,s,m)for n in map(int,sys.argv[4:])for w in ('circle','disk','gaussian')for m in ('static','fresh')for s in range(12345,12348)]))
