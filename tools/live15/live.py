from adapton.engine import Engine,TOP
from time import perf_counter_ns as now
import sys,gc,tracemalloc
from measure import cuts

tc=sys.argv[-1]=='type'
def run(space=False,alloc=False):
    duration=0
    def observe(phase,info):
        nonlocal duration
        duration+=now() if phase=='stop' else -now()
    if space:tracemalloc.start()
    gc.collect()
    gc.callbacks.append(observe)
    g=Engine(history=False)
    xs=[0 if tc else i+10 for i in range(8)]
    c=[g.cell('x'+str(i),[x]) for i,x in enumerate(xs)]
    def join(a,b,leaf):
        read=g.get if leaf else g.force
        x,y=read(a),read(b)
        if tc:return x if x==y else [2]
        r=[]
        i=j=0
        while i<len(x) and j<len(y):
            if x[i]<=y[j]:r.append(x[i]);i+=1
            else:r.append(y[j]);j+=1
        return r+x[i:]+y[j:]
    def build(i):
        if i>=8:return c[i-8]
        return g.thunk('t'+str(i),join,build(2*i),build(2*i+1),i>=4)
    root=build(1)
    if alloc:
        import memray,tempfile
        folder=tempfile.TemporaryDirectory()
        total=0
    for i in range(10001):
        if alloc and i-1 in cuts:
            name=folder.name+'/'+str(i)
            tracker=memray.Tracker(name,trace_python_allocators=True)
            tracker.__enter__()
        p=((i-1)//2)%8
        if "--fixed" in sys.argv:p=0
        if i:xs[p]=1 if i%2 else 0 if tc else p+10
        start=now()
        if i:g.put(c[p],[xs[p]])
        got=g.force(root)
        dt=now()-start
        assert got==([0 if len(set(xs))==1 else 2] if tc else sorted(xs))
        if i and not space and not alloc:print('T',dt)
        if i in cuts:
            assert g.counts()[4]==3*i,g.counts()
            if alloc:
                if i:
                    tracker.__exit__(None,None,None)
                    total+=sum(a.size for a in memray.FileReader(name).get_allocation_records() if a.allocator in (2,3,4))
                allocated[i]=total
                gc.collect()
                continue
            before=duration
            gc.collect()
            duration=before
            if space:
                size=tracemalloc.get_traced_memory()[0]
                es=[e for d in g._readers.values() for e in d.values()]
                top=sum(e.source==TOP for e in es)
                assert top==0
                print('C',i,len(g._nodes),len(es)-top,top,size,allocated[i],times[i])
                del es
            else:times[i]=duration
    gc.callbacks.remove(observe)
times={}
allocated={}
run()
gc.collect()
run(alloc=True)
gc.collect()
run(space=True)
