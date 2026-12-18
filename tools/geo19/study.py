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
assert len(samples)==40
data={}
for key,g in samples.items():
    data[key]={}
    assert set(g)==set(methods)
    for method in methods:
        trials=list(g[method].values())
        assert len(trials)==3 and all(len(t)==33 for t in trials)
        times=[med(t[i][0] for t in trials) for i in range(33)]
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
        finals=[t[-1][0] for t in trials]
        data[key][method]=[times,after,min(finals),max(finals),after[-1],work if method in ('reuse','trace') else []]
    if __name__=='__main__':
        print(key,*(v[4] for v in data[key].values()),sum(w[1] for w in work[1:]))
