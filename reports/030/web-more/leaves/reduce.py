"""Validate the matched leaf sessions. Report absolute post-GC heap sizes."""
from itertools import product
from pathlib import Path
from statistics import median
import json
import argparse

root = Path(__file__).resolve().parent
names = dict(eager='Adapton gaps', leaf='Adapton leaves', level='Incremental')
parser = argparse.ArgumentParser()
group = parser.add_mutually_exclusive_group()
group.add_argument('--wired',action='store_true')
group.add_argument('--edges',action='store_true')
args = parser.parse_args()
if args.edges:
    root = root.parent/'edges'
    names = dict(tree='Adapton fixed tree',bound='Adapton Bound',
                 fixed='Adapton Fixed',level='Incremental')
elif args.wired:
    root = root.parent/'wired'
    names = dict(leaf='Adapton memo',wired='Adapton fixed leaves',
                 tree='Adapton fixed tree',level='Incremental')
rotations = range(2*len(names))
seeds = [12345,12346,12347]
times, space, checks = {}, {}, {}
for line in (root/'samples.txt').read_text().splitlines():
    tag, payload = line.split(' ',1)
    if tag=='Chrome':
        continue
    v = json.loads(payload)
    if tag in ('CHECK','NATIVE_CHECK'):
        seed,ids = v[-2:]
        assert len(ids)==len(set(ids))==64 and all(0<=i<50000 for i in ids)
        assert (tag,seed) not in checks
        checks[tag,seed]=ids
    elif tag=='SPACE':
        seed,m,native,live,alloc = v
        assert len(native)==5 and len(live)==len(alloc)==3 and min(alloc)>0
        assert (seed,m) not in space
        web = [median(row[i] for row in live) for i in (1,2)] + [median(alloc)]
        space[seed,m] = {'Chrome':web,'Native':[native[1],native[2],native[4]]}
    else:
        case,n,seed,r,m,t = v
        assert case=='reverse' and n==50000 and len(t)==129 and t==sorted(t) and t[0]>0
        assert (tag,seed,r,m) not in times
        times[tag,seed,r,m]=t

assert set(times)==set(product(['WEB','NATIVE'],seeds,rotations,names))
assert set(space)==set(product(seeds,names))
for seed in seeds:
    assert checks['CHECK',seed]==checks['NATIVE_CHECK',seed]
assert checks['CHECK',12345][:2]==[11351,31566]

cases,summary=[],[]
for tag,backend in [('WEB','Chrome'),('NATIVE','Native')]:
    curves={}
    table=[]
    for m,name in names.items():
        def values(f):
            return [median(f(times[tag,s,r,m]) for r in rotations)/1e6 for s in seeds]
        curve=[median(values(lambda t:t[i])) for i in range(129)]
        curves[name]=curve
        heap=[median(space[s,m][backend][j] for s in seeds)/1e6 for j in range(3)]
        row=[name,curve[-1],curve[0],median(values(lambda t:t[-1]-t[0])),*heap]
        table.append(row)
        print(backend, *row, 'by seed', *values(lambda t:t[-1]))
    cases.append([backend,50000,128,curves])
    summary.append(sorted(table,key=lambda x:x[1]))
(root/'data.json').write_text(json.dumps([cases,summary],separators=(',',':'))+'\n')
