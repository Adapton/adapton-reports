"""Combine paired trial medians. Each workload has its own fresh baseline."""
import csv, sys
from collections import defaultdict
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent/'tc10'), str(here.parent/'tc2')]
from analyze import ports, analyze
from stats import P, read
from cumulative import depth_data, costs

def native(key):
    runs = defaultdict(list)
    with (here/f'{key}.csv').open() as f:
        for trial,shape,n,k,d,j,g,o,s in csv.reader(f):
            assert n=='1024' and min(int(g),int(o),int(s))>0
            runs[shape,int(k),int(d),int(trial)].append((int(j),int(g)/1000,int(o)/1000,int(s)/1000))
    assert len(runs)==180
    for shape in ('large','shadow','scope'):
        methods = {}
        for k in (6,3,0):
            for d in (0,3,6,9):
                trials = []
                for trial in range(1,6):
                    rows = runs[shape,k,d,trial]
                    assert [r[0] for r in rows]==list(range(-1,30))
                    _,g,o,s = rows[0]
                    trials.append((g+o,g,o,s,median(r[3] for r in rows[1:]),
                                   median(r[1]+r[2] for r in rows[1:])))
                fields = ('first','build','output','initialfresh','editfresh','full')
                methods[f'K{k} D{d}'] = dict(zip(fields,map(median,zip(*trials))))
        yield f'{ports[key]} · {shape} · 1,024 · depth sweep',costs(methods)

def datasets():
    data = dict(native('py'))
    data.update(native('ts'))
    data.update(depth_data({l:read([P/'comparison/grid.csv.gz'],l,True) for l in ('ml','rs')}))
    for key,name in sorted(ports.items(),key=lambda p:p[1]):
        archived = analyze(here.parent/'tc2/raw'/f'{key}.csv')
        for large,n in sorted({(l,n) for l,n,k in archived},reverse=True):
            group = {f'K{k}':v for (l,m,k),v in archived.items() if (l,m)==(large,n)}
            fresh = [median(row[i] for row in group.values()) for i in (2,3)]
            label = f"{name} · {'large' if large else 'small'} · {n:,} · graph only"
            data[label] = {'Fresh':fresh,**{k:v[:2] for k,v in group.items()}}
    assert len(data)==84 and sum(len(v)-1 for v in data.values())==468
    return data
