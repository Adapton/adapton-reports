import csv
from pathlib import Path
from statistics import median as med
here=Path(__file__).resolve().parent
methods=['scan','rebuild','direct','derived','reuse','trace']
samples={}
for file in ['trials.csv','hot.csv','trace.csv','trace-hot.csv']:
    with (here/file).open() as f:
        for r in csv.DictReader(f):
            key='-'.join(r[k] for k in ['n','edit','k'])
            row=samples.setdefault(key,{}).setdefault(r['method'],{}).setdefault(r['trial'],[])
            assert int(r['t'])==len(row)
            fields = (['chunks','insertions','merges','gets','repairs'] if r['method']=='trace'
                      else ['blocks','old','new','writes','gets','repairs','qreads','reuses'])
            row.append((float(r['ms']),*(int(r[k]) for k in fields)))
# Edit patterns differ only after the initial search. Retain all raw
# measurements and share a single estimate per scene size and demand.
shared_methods=('rebuild','direct')
patterns=('insert','remove','replace','swap','hot')
trial_ids={str(i) for i in range(7)}
shared={}
for n in (10000,50000,100000,1000000):
    for k in (8,64):
        initial=[]
        for kind in patterns:
            g=samples[f'{n}-{kind}-{k}']
            for m in shared_methods:
                assert set(g[m])==trial_ids
                initial.extend(t[0] for t in g[m].values())
        assert len(initial)==70
        assert all(row[1:]==initial[0][1:] for row in initial)
        shared[n,k]=round(med(row[0] for row in initial),6)
assert len(samples)==40
# Only the intercept changes. Within a trial all edit increments stay intact.
def total_ms(trial, i, start):
    if start is None:
        return trial[i][0]
    return round(start + (trial[i][0] - trial[0][0]), 6)

data={}
for key,g in samples.items():
    data[key]={}
    size,_,demand=key.split('-')
    base=shared[int(size),int(demand)]
    assert set(g)==set(methods)
    for method in methods:
        trials=list(g[method].values())
        assert set(g[method])==trial_ids and all(len(t)==33 for t in trials)
        start=base if method in shared_methods else None
        times=[med(total_ms(t,i,start) for t in trials) for i in range(33)]
        after=[med(round(t[i][0]-t[0][0],6) for t in trials) for i in range(33)]
        assert times==sorted(times) and after==sorted(after)
        work=[x[1:] for x in trials[0]]
        assert all([x[1:] for x in t]==work for t in trials)
        if method=='derived':
            reference=[w[:6] for w in work]
        if method=='reuse':
            assert reference==[w[:6] for w in work]
            assert work[0][-1]==0 and work[0][-2]>0
            assert all((w[-1],w[-2]>0) in [(0,True),(1,False)] for w in work)
            if '-hot-' in key: assert not any(w[-1] for w in work)
            if '-swap-' in key: assert all(w[-1] for w in work[1:])
        if method=='trace':
            n,kind,k=key.split('-')
            n=int(n)
            total=(n+4095)//4096
            assert work[0][:3]==(total,n,total-1)
            for i,(steps,inserts,merges,gets,repairs) in enumerate(work[1:],1):
                assert repairs==steps+merges
                assert steps==(2 if kind=='swap' else 1)
                last=n-4096*(total-1)
                if kind=='replace':
                    assert inserts in (4096,last)
                else:
                    assert inserts==4096+{'insert':i,'remove':-i,'swap':last}.get(kind,0)
                # A leaf repair reaches only its ancestors. Endpoint paths
                # meet at the root, which must be recomputed exactly once.
                def depth(lo,hi,j):
                    if hi-lo==1: return 0
                    mid=(lo+hi)//2
                    return 1+(depth(lo,mid,j) if j<mid else depth(mid,hi,j))
                if kind=='replace':
                    assert repairs-1 in {depth(0,total,j) for j in range(total)}
                else:
                    expected=1+depth(0,total,0)
                    if kind=='swap': expected+=depth(0,total,total-1)
                    assert repairs==expected
        finals=[total_ms(t,32,start) for t in trials]
        data[key][method]=[times,after,min(finals),max(finals),after[-1],work if method in ('reuse','trace') else []]
    for m in shared_methods:
        times,after=data[key][m][:2]
        assert times[0]==base
        assert all(round(v-base,6)==a for v,a in zip(times,after))
    if __name__=='__main__':
        print(key,*(v[4] for v in data[key].values()),sum(w[1] for w in work[1:]))
