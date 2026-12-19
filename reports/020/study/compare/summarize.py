"""Summarize the performance and counter runs, optionally as explorer JSON."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

seeds = range(12345, 12348)
variants = ['fresh', 'exact', 'test']
labels = dict(arc='Directed cost',tile='Tile cost',small='Unit nudges',
              jump='Random heights',extreme='New extremes')
out = defaultdict(dict)
for path in ('weighted','hull'):
    groups = defaultdict(dict)
    with Path(path+'.csv').open() as f:
        for s,n,w,k,r,a,*nums in csv.reader(f):
            g = groups[int(n),w,int(k)]
            key = int(s),int(r),a
            assert key not in g
            v = list(map(int,nums))
            assert len(v)==8 and (int(r)==0 or not any(v[2:]))
            g[key] = v
    assert len(groups)==(12 if path=='weighted' else 18)
    for (n,w,k),data in sorted(groups.items()):
        assert len(data)==72
        def metric(a,i):
            def time(s,r):
                v=data[s,r,a]
                return v[i] if i<2 else sum(v[:2])
            return median(median(time(s,r) for r in range(1,8)) for s in seeds)/1000
        def count(a,i):
            return sum(data[s,0,a][i] for s in seeds)
        name=(f'A* · {14*n} × {16*n}' if path=='weighted' else f'Hull · {n:,} points')+' · '+labels[w]
        times=[[metric(a,i) for a in variants] for i in (1,0,8)]
        counts=[[None]+[count(a,i) for a in variants[1:]] for i in range(2,8)]
        out[name][k]=times+counts
        if '--json' not in sys.argv:
            print(n,w,k,*['/'.join(map(str,v[1:])) for v in counts],
                  *['/'.join(map(str,t)) for t in (times[1],times[0],times[2])])
assert len(out)==10 and all(set(rows)=={3,5,7} for rows in out.values())
if '--json' in sys.argv:
    print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
