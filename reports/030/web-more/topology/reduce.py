"""Summarize each runtime independently. Run from this directory."""
from itertools import product
from pathlib import Path
from statistics import median
import json
import subprocess
import sys

methods = dict(eager='Adapton eager', level='Incremental level', peer='Incremental balanced')
seeds = [12345, 12346, 12347]
rows = []
schedules = {}
for tag, check, backend in [('WEB','CHECK','Chrome'), ('NATIVE','NATIVE_CHECK','Native')]:
    traces = {}
    for line in Path('samples.txt').read_text().splitlines():
        kind, data = line.split(' ',1)
        if kind == check:
            seed, ids = json.loads(data)[-2:]
            assert len(set(ids)) == len(ids) == 64 and all(0<=i<50000 for i in ids)
            assert (tag,seed) not in schedules
            schedules[tag,seed] = ids
        if kind == tag:
            case,n,seed,r,m,v = json.loads(data)
            assert case=='reverse' and n==50000 and len(v)==129 and v==sorted(v) and v[0]>0
            assert (seed,r,m) not in traces
            traces[seed,r,m] = v
    assert set(traces)==set(product(seeds,range(6),methods))

    def per_seed(m,f):
        return [median(f(traces[s,r,m]) for r in range(6))/1e6 for s in seeds]

    def results(m):
        return [median(per_seed(m,f)) for f in (lambda v:v[-1], lambda v:v[-1]-v[0], lambda v:v[0])]

    for m in sorted(methods,key=results):
        end=per_seed(m,lambda v:v[-1])
        print(backend, methods[m], 'session / repairs / opening', *results(m), 'by seed', *end)
    curves = {methods[m]:[median(per_seed(m,lambda v:v[i])) for i in range(129)] for m in methods}
    rows.append([backend,50000,128,curves])
for seed in seeds:
    ids=schedules['WEB',seed]
    assert ids==schedules['NATIVE',seed]
    if len(sys.argv)>1:
        subprocess.run([sys.argv[1],str(seed),*map(str,ids)],check=True)
Path('curves.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
