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
            fields = (['steps','insertions','gets','repairs'] if r['method']=='trace'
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
            assert work[0][:2]==(total,n)
            for i,(steps,inserts,gets,repairs) in enumerate(work[1:],1):
                assert steps==repairs and 0<steps<=total
                if kind!='replace': assert steps==total
                length=n+{'insert':i,'remove':-i}.get(kind,0)
                assert inserts==length-(total-steps)*4096
        finals=[t[-1][0] for t in trials]
        data[key][method]=[times,after,min(finals),max(finals),after[-1],work if method in ('reuse','trace') else []]
    if __name__=='__main__':
        print(key,*(v[4] for v in data[key].values()),sum(w[1] for w in work[1:]))
