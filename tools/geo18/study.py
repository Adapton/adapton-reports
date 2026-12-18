from csv import DictReader
from statistics import median
from pathlib import Path
from collections import defaultdict
here=Path(__file__).parent
marks=[0,1,4,16,64,256,1024]
methods=['scan','plain','quad','pack2','pack3','side','plainSide']
extra=['scan','plainSide','side','plainReach','reach','plainMin','minID']
def read(file='trials.csv'):
    base=extra if file in ('double.csv','miss.csv') else methods
    if file in ('gap.csv','head.csv'):
        base=['scan','plainReach','reach','plainGap','gap']
    if file=='buckets.csv':
        base=['scan','plainGap','gap','plainCursor','cursor']
    if file in ('membership.csv','scale.csv'):
        base=['scan','plainCursor','cursor','plainSet','setOnly']
    samples=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    with (here/file).open() as f:
        for row in DictReader(f):
            key='-'.join(row[x] for x in ('n','pattern','query'))
            trial=samples[key][row['method']][int(row['trial'])]
            assert int(row['edits'])==marks[len(trial)]
            trial.append((float(row['ms']),int(row['gets'])))
    result={}
    for key,group in samples.items():
        layouts=base+(['short'] if base==extra and key.endswith(('-top','-ties')) else [])
        assert set(group)==set(layouts) and all(set(ts)=={0,1,2} and all(len(t)==7 for t in ts.values()) for ts in group.values())
        result[key]={}
        for m in layouts:
            ts=list(group[m].values())
            elapsed=[median(a[i][0] for a in ts) for i in range(7)]
            assert elapsed==sorted(elapsed)
            reads=[a[-1][1]-a[0][1] for a in ts]
            assert len(set(reads))==1
            result[key][m]=[elapsed,reads[0],min(t[-1][0] for t in ts),max(t[-1][0] for t in ts),median(t[-1][0]-t[0][0] for t in ts)]
    return result
if __name__=='__main__':
    data=read()
    print('complete',len(data))
    for k,g in data.items():
        if k.startswith('4096') or k.startswith('1024-seam'):
            print(k,*[round(g[m][0][-1],2) for m in methods],g['quad'][1],g['side'][1])

def updates(file='updates.csv'):
    trials=3 if file=='scale-updates.csv' else 8
    raw=defaultdict(dict)
    with (here/file).open() as f:
        for r in DictReader(f):
            key=r['n']+'-'+r['trace']
            sample=raw[key].setdefault(r['method'],{})
            idx=int(r['trial'])
            assert idx not in sample
            sample[idx]=[float(r['ms']),int(r['bytes']),int(r['moves']),int(r['visits'])]
    result={}
    for key,methods_ in raw.items():
        assert set(methods_)=={'cursor','setOnly','plainCursor','plainSet'}
        counts={(x[2],x[3]) for runs in methods_.values() for x in runs.values()}
        assert len(counts)==1
        moves,visits=counts.pop()
        row={'moves':moves,'visits':visits}
        for m,runs in methods_.items():
            assert set(runs)==set(range(trials))
            ms,b,*_=zip(*runs.values())
            row[m]=[median(ms),min(ms),max(ms),median(b)/2**20]
        result[key]=row
    assert len(result)==(12 if trials==3 else 9)
    return result
