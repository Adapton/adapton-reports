"""Repeat full sessions with normal cyclic collection enabled. Each session gets a fresh engine."""
from pathlib import Path
import gc,json,sys,weakref,subprocess
from time import perf_counter_ns as now
here=Path(__file__).resolve().parent
if len(sys.argv)==2:
    variants=['before','release','detach','builder']
    results={k:[] for k in variants}
    for i in range(8):
        for k in variants[i%4:]+variants[:i%4]:
            d=Path(sys.argv[1])/('before' if k=='builder' else k)
            results[k].append(json.loads(subprocess.check_output([sys.executable,__file__,d,k])))
    (here/'raw/batches.json').write_text(json.dumps(results)+'\n')
    sys.exit()
path=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(path))
src=(path/'main.py').read_text().split('for line in sys.stdin:')[0]
if sys.argv[2]=='builder':
    src=src.replace('root = build(1,0,len(xs))','root = build(1,0,len(xs))\n    del build')
exec(src)
refs=[]
class Tracked(Engine):
    def __init__(self):
        super().__init__()
        refs.append(weakref.ref(self))
Engine=Tracked
seed=11
xs=[]
for i in range(32768):
    if i%256==0:xs.append([])
    seed=seed*48271%2147483647
    xs[-1].append(seed)
edits=[]
for i in range(16):
    p=(11+37*i)%128
    edits.append((p,[-i-1]+xs[p][1:]))
expected=[row[:256] for row in plain(xs,edits)]
assert incremental(xs,edits,256)==expected
refs.clear()
gc.collect()
assert gc.isenabled()
times=[]
def hook(phase,info): times.append(now())
gc.callbacks.append(hook)
t0=now()
for _ in range(32):
    assert incremental(xs,edits,256)==expected
elapsed=now()-t0
gc.callbacks.remove(hook)
assert len(refs)==32 and len(times)%2==0
alive=sum(ref() is not None for ref in refs)
start=now()
gc.collect()
end=now()
assert all(ref() is None for ref in refs)
print(json.dumps([elapsed,sum(b-a for a,b in zip(times[::2],times[1::2])),alive,end-start]))
