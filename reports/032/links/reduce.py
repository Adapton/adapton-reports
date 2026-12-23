"""Check all six fixed-link jobs and reproduce the session and step tables."""
import json
import sys
from itertools import product
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parent
seeds = (17, 42, 73)
targets = ('chrome','native')
names = dict(stock='Equality', bound='Bound', fixed='Fixed', direct='Direct',
             peer='Incremental', typedpeer='Incremental typed')
steps = [('bound','stock'),('fixed','bound'),('direct','fixed'),('direct','stock')]
title_text = 'Fixed connections'
if sys.argv[1:] == ['--inline']:
    root = root.parent/'inline'
    title_text = 'Spatial inlining'
    names = dict(fixed='Fixed', boxed='Boxed', inline='Inline', masks='Masks',
                 peer='Incremental', typedpeer='Incremental typed')
    steps = [('boxed','fixed'),('inline','boxed'),('masks','inline'),('masks','fixed')]
elif sys.argv[1:] == ['--signaled']:
    root = root.parent/'signaled'
    title_text = 'Per-thunk signaled masks'
    names = dict(fixed='Fixed', maintain='Maintain', mask='Mask', skip='Skip',
                 peer='Incremental', typedpeer='Incremental typed')
    steps = [('maintain','fixed'),('mask','maintain'),('skip','mask'),('skip','fixed')]
elif sys.argv[1:]:
    raise SystemExit('usage: reduce.py [--inline | --signaled]')
headings = ' | '.join(f'{names[a]} − {names[b]}' for a,b in steps)
last, first = steps[-1]
jobs = list(product(('lazy','plain'),('near','far','uses')))
samples = {}
checks = {}
for p,k in jobs:
    work, counts, times = {}, {}, {}
    for line in (root/f'{p}-{k}.txt').read_text().splitlines():
        tag, record = line.split(' ',1)
        if tag == 'Chrome':
            continue
        width, kind, policy, seed, *data = json.loads(record)
        assert (width,kind,policy) == (512,k,p)
        if tag == 'TRACE':
            r, target, method, v = data
            key = seed, r, target, method
            assert key not in times and len(v)==129 and v==sorted(v) and v[0]>0
            times[key] = v
        else:
            rows, = data
            table = {'WORK':work, 'COUNTS':counts}[tag]
            assert len(rows)==129 and seed not in table
            table[seed] = rows
    assert set(times)==set(product(seeds,range(6),targets,names))
    assert set(work)==set(counts)==set(seeds)
    for seed in seeds:
        assert work[seed][0]==[97,50000] and counts[seed][0][3]==97
        for c,w in zip(counts[seed][1:],work[seed][1:]):
            assert len(c)==11 and c[3]==0 and c[4]==w[0]
    samples[p,k] = times
    checks[p,k] = [median(sum(c[i] for c in counts[s][1:]) for s in seeds)
                   for i in (4,5,8,9)]


def summarize(data, target):
    def paired(method, fn, base=None):
        def measure(s,r):
            v = fn(data[s,r,target,method])
            return v if base is None else v-fn(data[s,r,target,base])
        return [median(measure(s,r) for r in range(6)) for s in seeds]

    def session(v):
        return v[-1]

    def repair(v):
        return v[-1]-v[0]

    rows = []
    for m,name in names.items():
        t,o,r = [median(paired(m,fn))/1000 for fn in (session,lambda v:v[0],repair)]
        wins = sum(x<0 for x in paired(m,session,'typedpeer'))
        rows.append((t,name,o,r,wins if m!='typedpeer' else '—'))
    savings = sum(v<0 for v in paired(last,repair,first))
    comparisons = []
    if last == 'skip':
        for client in ('maintain','mask','skip'):
            diffs = paired(client, repair, first)
            totals = paired(client,session,first)
            comparisons.append((client, median(totals)/1000, median(diffs)/1000,
                                sum(d<0 for d in totals),sum(d<0 for d in diffs)))
    return sorted(rows), [median(paired(a,repair,b))/1000 for a,b in steps], savings, comparisons


out = [f'# {title_text} through edit 128', '', '[Study and method](README.md)', '',
       'All times are ms. Lower is better. Session includes opening and all repairs. '
       'Wins count seeds with a strictly lower median paired session difference than '
       'typed Incremental. Each metric uses the median of six rotations per seed, then '
       'the median of three seeds. Independent medians need not add up.', '']
for target,title in zip(targets, ('Chrome after js_of_ocaml','Native OCaml')):
    out.extend(['## '+title,'','### Repair time changes','',
                'Each column subtracts the second client from the first within a rotation. '
                'Negative means a saving. The last column covers all three steps together.', '',
                f'| Workload | {headings} | Seeds saving repair time vs {names[first]} (of 3) |',
                '|---|---:|---:|---:|---:|---:|'])
    summaries = {(p,k):summarize(samples[p,k],target) for p,k in jobs}
    for p,k in jobs:
        _, diff, savings, _ = summaries[p,k]
        out.append(f'| {p} · {k} | '+' | '.join(f'{x:+.2f}' for x in diff)+f' | {savings} |')
    out.append('')
    if last == 'skip':
        out.extend(['### Paired changes from Fixed', '',
                    'Negative changes favor the variant. Wins count seeds with a strictly '
                    'lower median paired time than Fixed. Each row has three seeds.', '',
                    '| Workload | Variant | Session change | Repair change | Session wins | Repair wins |',
                    '|---|---|---:|---:|---:|---:|'])
        for p,k in jobs:
            for client,t,r,sw,rw in summaries[p,k][3]:
                out.append(f'| {p} · {k} | {names[client]} | {t:+.2f} | {r:+.2f} | {sw} | {rw} |')
        out.append('')
    for p,k in jobs:
        rows,_,_,_ = summaries[p,k]
        out.extend([f'### {p.title()} · {k}', '',
                    '| Client | Session | Opening | Repairs | Wins vs typed Incremental (of 3) |',
                    '|---|---:|---:|---:|---:|'])
        for t,label,o,r,wins in rows:
            out.append(f'| {label} | {t:.2f} | {o:.2f} | {r:.2f} | {wins} |')
        out.append('')
out.extend(['## Adapton work across repairs', '',
            'All four Adapton builds matched at each demand. Median totals across seeds follow.', '',
            '| Workload | Reevaluations | Signals | Repair checks | Readers scanned |',
            '|---|---:|---:|---:|---:|'])
for (p,k), values in checks.items():
    out.append(f'| {p} · {k} | '+' | '.join(f'{x:,}' for x in values)+' |')
(root/'results.md').write_text('\n'.join(out)+'\n')
