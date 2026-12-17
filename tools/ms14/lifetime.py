"""Run in a fresh process for each variant. Keep output checks outside the measurements."""
import gc,weakref,json,tracemalloc,tempfile,sys
from pathlib import Path
import memray
here=Path(__file__).resolve().parent
path=Path(sys.argv[1]).resolve()
kind=sys.argv[2]
sys.path.insert(0,str(path))
from adapton import Engine
code=(path/'main.py').read_text().split('for line in sys.stdin:')[0]
if kind=='builder':
    code=code.replace('root = build(1,0,len(xs))','root = build(1,0,len(xs))\n    del build')
exec(code)
refs=[]
class Tracked(Engine):
    def __init__(self):
        super().__init__()
        refs.append(weakref.ref(self))
def run(seed,cap):
    global Engine
    xs=[]
    for i in range(32768):
        if i%256==0:xs.append([])
        seed=seed*48271%2147483647
        xs[-1].append(seed)
    edits=[]
    for i in range(16):
        p=(11+37*i)%128
        edits.append((p,[-i-1]+xs[p][1:]))
    expected=[r[:cap] for r in plain(xs,edits)]
    original=Engine
    Engine=Tracked
    refs.clear()
    gc.collect()
    gc.disable()
    try:
        tracemalloc.start()
        result=incremental(xs,edits,cap)
        live,peak=tracemalloc.get_traced_memory()
        assert result==expected
        del result
        retained=tracemalloc.get_traced_memory()[0]
        assert len(refs)==1
        alive=refs[0]() is not None
        nodes=len(refs[0]()._nodes) if alive else 0
        gc.collect()
        assert refs[0]() is None
        collected=tracemalloc.get_traced_memory()[0]
    finally:
        tracemalloc.stop()
        gc.enable()
        Engine=original
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'alloc.bin'
        gc.collect()
        with memray.Tracker(f,trace_python_allocators=True):
            result=incremental(xs,edits,cap)
        assert result==expected
        count=volume=0
        for a in memray.FileReader(f).get_allocation_records():
            if a.allocator in (2,3,4):
                volume+=a.size
                count+=1
    return [int(alive),nodes,live,peak,retained,collected,count,volume]
rows=[[seed,c,*run(seed,c)] for seed in range(11,16) for c in (256,3276,32768)]
(here/'raw'/f'life-{kind}.json').write_text(json.dumps(rows)+'\n')
