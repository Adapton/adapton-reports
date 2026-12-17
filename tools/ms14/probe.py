from pathlib import Path
import csv, sys, json, hashlib, gc, tracemalloc, cProfile
from time import perf_counter_ns as now
here=Path(__file__).resolve().parent
name=sys.argv[1]
sys.path[:0]=[str(Path.cwd()),str(here.parent/'ms13')]
from history import python_driver
src=Path('main.py').read_text()
logged=python_driver(src)
exec(src.split('for line in sys.stdin:')[0])
def execute(n,s,c):
    state=s
    xs=[]
    for i in range(n):
        state=state*48271%2147483647
        if i%256==0:xs.append([])
        xs[-1].append(state)
    edits=[]
    for i in range(16):
        p=(11+37*i)%len(xs)
        edits.append((p,[-i-1]+xs[p][1:]))
    expected=[r[:c] for r in plain(xs,edits)]
    rows,h=logged(xs,edits,c)
    assert rows==expected and len(rows)==17
    digest=hashlib.sha256(json.dumps(h,separators=(',',':')).encode()).hexdigest()
    del h,rows
    assert incremental(xs,edits,c)==expected
    if name!='before':return [n,s,c,digest]
    gc.collect()
    pr=cProfile.Profile()
    pr.enable()
    got=incremental(xs,edits,c)
    pr.disable()
    assert got==expected
    times=dict(local=0,signal=0,repair=0,equality=0,records=0,other=0)
    for stat in pr.getstats():
        fn=getattr(stat.code,'co_name',str(stat.code))
        label='other'
        if fn in ('join','leaf') or 'builtins.sorted' in fn or "'sort' of 'list'" in fn: label='local'
        elif fn in ('_signal','_mark'):label='signal'
        elif fn in ('_repair','_demand','force','_holds'):label='repair'
        elif fn=='_same':label='equality'
        elif fn in ('_event','_node_record','_edge_record'):label='records'
        times[label]+=round(stat.inlinetime*1e9)
    del got
    gc.collect()
    pauses=[]
    def track(phase,info):pauses.append(now())
    gc.callbacks.append(track)
    start=now()
    got=incremental(xs,edits,c)
    elapsed=now()-start
    gc.callbacks.remove(track)
    assert got==expected and len(pauses)%2==0
    del got
    gc.collect()
    tracemalloc.start()
    got=incremental(xs,edits,c)
    live,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert got==expected
    return [n,s,c,digest,times,elapsed,sum(b-a for a,b in zip(pauses[::2],pauses[1::2])),peak]
records=[execute(n,s,c) for n in [4096,8192,16384,32768] for s in range(11,16) for c in (256,n//10,n)]
(here/'raw'/f'py-{name}.json').write_text(json.dumps(records)+'\n')
