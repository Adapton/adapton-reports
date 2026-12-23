"""Matched whole-client replay. Each command keeps its own generator and oracle."""
from pathlib import Path
import subprocess as sp, json,sys,concurrent.futures as cf
lang,folder=sys.argv[1:3]
jobs=[]
def add(tag,n,cmd,variant='adapton',steps=128):
    for seed in ([17,42,73] if lang=='ml' and cmd.split()[0] in ['scope','single'] else [12345,12346,12347]):
        jobs.append((tag,n,seed,cmd,variant,steps))
if lang=='ml':
    for dist in ['gaussian','disk']:
        for n in [10000,50000]:add(dist,n,f'hull S {n} {dist} 7 C M pivot ordinary pivot','isolate',32)
    for n in [10000,50000]:add('reverse',n,f'reversal M {n} S 0 C')
    for n in [10000,50000,100000]:
        for w in [1,8]:
            for v in ['general','bespoke']:add(v+str(w),n,f'{"scope" if w==8 else "single"} M {n} 9 S C {w}',v)
    for n in [128,256,512]:
        for side in 'AB':add('matrix'+side,n,f'matrix S {n} {side} C M','adapton',32)
    for dist in ['uniform','clustered']:
        for n in [100000,1000000]:add('quad'+dist,n,f'quad S {n} {dist} C M')
else:
    for n in [10000,50000]:
        for w in [1,8]:
            for v in ['general','bespoke']:add(v+str(w),n,f'scope {w} {n} 9 S C M',v)
for d in (['first','10','25','50','100'] if lang=='ml' else ['first','10']):
    add('sort'+d,100000,f'demand S {d} C M')
def run(job):
    tag,n,seed,cmd,variant,steps=job
    p=Path(f'{lang}-{tag}-{n}-{seed}.json')
    if p.exists():return
    data=[]
    for r in range(-1,3):
        for c in ['fresh',variant][::1 if (r+seed)%2 else -1]:
            exe,*args=cmd.replace('S',str(seed)).replace('M','check' if r<0 else 'time').replace('C',c).split()
            out=sp.check_output([Path(folder)/exe,*args],text=True)
            if r<0:continue
            if lang=='rs': row=json.loads(out)
            else:
                row=list(map(int,out.split(',')[7:] if exe=='reversal' else out.split()))
                if exe in ['scope','single','reversal']:row=[x*1000 for x in row]
            assert len(row)==steps+1 and row==sorted(row) and row[0]>0
            data.append([c,r,row])
    p.write_text(json.dumps([lang,tag,n,seed,data],separators=(',',':')))
    print(p,flush=True)
with cf.ThreadPoolExecutor(max_workers=int(sys.argv[3])) as pool:
    results=[pool.submit(run,j) for j in jobs]
    failures=[]
    for j,r in zip(jobs,results):
        if r.exception():
            failures.append(j)
            print('FAILED',j,r.exception(),flush=True)
    if failures:raise SystemExit(1)
