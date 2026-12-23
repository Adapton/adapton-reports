"""Validate all six jobs and regenerate the published timing and count tables."""
from itertools import product
from pathlib import Path
from statistics import median
import json

here = Path(__file__).resolve().parent
seeds = (17, 42, 73)
systems = ('stock', 'tag', 'side', 'both', 'peer', 'profile')
targets = ('chrome', 'native')
jobs = list(product(('lazy', 'plain'), ('near', 'far', 'uses')))
times, probes, counts, work = {}, {}, {}, {}
for policy, kind in jobs:
    for line in (here / f'{policy}-{kind}.txt').read_text().splitlines():
        tag, rest = line.split(' ', 1)
        if tag == 'Chrome':
            continue
        w, k, p, seed, *data = json.loads(rest)
        assert w == 512 and (p, k) == (policy, kind)
        key = p, k, seed
        if tag == 'WORK':
            assert key not in work and len(data[0]) == 129 and data[0][0][1] == 50000
            work[key] = data[0]
            continue
        assert tag == 'TRACE'
        rep, env, method, v, *profile = data
        run = p, k, seed, rep, env, method
        assert run not in times and len(v) == 129 and v == sorted(v) and v[0] > 0
        times[run] = v
        if method == 'profile':
            durations, calls = profile
            assert len(durations) == 9 and len(calls) == 10
            assert counts.setdefault(key, calls) == calls
            assert abs(sum(durations) - (v[-1] - v[0])) < 1500
            probes[run[:-1]] = durations
        else:
            assert not profile
assert set(times) == {(p,k,*r) for p,k in jobs for r in product(seeds,range(6),targets,systems)}
assert set(counts) == set(work) == {(p,k,s) for p,k in jobs for s in seeds}
for key, c in counts.items():
    assert c[2] == 3*c[5]
    assert c[1] == 128 and c[7] == c[8] == sum(x[0] for x in work[key][1:])

out = ['# Repair measurements', '', '[Study design and interpretation](README.md)', '',
       'Times are ms. Each metric takes the median across six rotations per seed, '
       'then across three seeds. Session includes opening. Repair excludes opening. '
       'Each difference is computed within a rotation before taking medians. '
       'A negative difference means less repair time than stock Adapton.', '']


def table(labels):
    out.extend(['| ' + ' | '.join(labels) + ' |', '|---|' + '---:|' * (len(labels)-1)])


def row(name, values, fmt='.2f'):
    out.append('| ' + name + ' | ' + ' | '.join(format(x, fmt) for x in values) + ' |')


for target, title in zip(targets, ['Chrome after js_of_ocaml', 'Native OCaml']):
    out.extend(['## '+title, '', '### Uninstrumented clients', ''])
    for p, k in jobs:
        def metric(fn):
            return median(median(fn((p,k,s,r,target)) for r in range(6))
                          for s in seeds) / 1000

        def repair(key, m):
            v = times[key+(m,)]
            return v[-1]-v[0]

        out.extend([f'#### {p.title()} · {k}', ''])
        table(['Client', 'Session', 'Repair', 'Repair difference'])
        for m, label in zip(systems, ['Adapton', 'Version', 'Side', 'Both', 'Incremental']):
            row(label, [metric(lambda key: times[key+(m,)][-1]),
                        metric(lambda key: repair(key,m)),
                        metric(lambda key: repair(key,m)-repair(key,'stock'))])
        wins = sum(median(repair((p,k,s,r,target),'tag')-repair((p,k,s,r,target),'stock')
                          for r in range(6)) < 0 for s in seeds)
        out.extend(['', f'Version reduced median paired repair time on {wins} of 3 seeds.', ''])
    out.extend(['### Instrumented Adapton repairs', '',
                'Exclusive clock readings include probe costs. Compare the timed build '
                'with stock to gauge perturbation. Columns have independent medians.', ''])
    table(['Trace','Stock','Timed','Editor','Graph','Input equality','Env equality',
           'Signal','Poke','Put','Finish','Checker'])
    for p,k in jobs:
        row(p+' · '+k, [metric(lambda key: repair(key,m)) for m in ('stock','profile')]
            + [metric(lambda key: probes[key][i]) for i in range(9)])
    out.append('')
out.extend(['## Calls across 128 edits', '',
            'Counts match across rotations and targets for each seed. Physical hits skip structural comparison.', ''])
table(['Trace','Input equality','Env equality','Signal','Poke','Put','Finish','Checker','Physical hits'])
for p,k in jobs:
    row(p+' · '+k, [median(counts[p,k,s][i] for s in seeds) for i in range(2,10)], ',d')
(here / 'results.md').write_text('\n'.join(out)+'\n')
