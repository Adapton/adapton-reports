import csv
from pathlib import Path
from statistics import median as med
here=Path(__file__).resolve().parent
samples={}
for file in ['trials.csv','hot.csv']:
    with (here/file).open() as f:
        for r in csv.DictReader(f):
            key='-'.join(r[k] for k in ['n','edit','k'])
            row=samples.setdefault(key,{}).setdefault(r['method'],{}).setdefault(r['trial'],[])
            assert int(r['t'])==len(row)
            row.append((float(r['ms']),*(int(r[k]) for k in ['blocks','old','new','writes','gets','repairs'])))
assert len(samples)==40
data={}
for key,g in samples.items():
    data[key]={}
    assert len(g)==4
    for method in ['scan','rebuild','direct','derived']:
        trials=list(g[method].values())
        assert len(trials)==3 and all(len(t)==33 for t in trials)
        times=[med(t[i][0] for t in trials) for i in range(33)]
        assert times==sorted(times)
        work=[x[1:] for x in trials[0]]
        assert all([x[1:] for x in t]==work for t in trials)
        finals=[t[-1][0] for t in trials]
        data[key][method]=[times,sum(x[4] for x in work[1:]),min(finals),max(finals),med(round(t[-1][0]-t[0][0],6) for t in trials),work if method=='derived' else []]
    if __name__=='__main__' and key.startswith('1000000'):
        print(key,*[(round(v[0][0],2),round(v[4],3)) for v in data[key].values()],work[1])
