"""Recompute the equality trial tables from the archived job records."""
import json
from itertools import product
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parent
seeds = (17, 42, 73)
targets = ('chrome', 'native')
names = dict(stock='Adapton', source='Adapton input', env='Adapton env',
             both='Adapton both', peer='Incremental', typedpeer='Incremental typed')
jobs = list(product(('lazy','plain'), ('near','far','uses')))
samples = {}
for policy, kind in jobs:
    data, work = {}, {}
    for line in (root / f'{policy}-{kind}.txt').read_text().splitlines():
        tag, body = line.split(' ',1)
        if tag == 'Chrome':
            continue
        width, k, p, seed, *rest = json.loads(body)
        assert (width,k,p) == (512,kind,policy)
        if tag == 'WORK':
            assert seed not in work and len(rest[0]) == 129 and rest[0][0] == [97,50000]
            work[seed] = rest[0]
        else:
            assert tag == 'TRACE'
            rep, target, method, v = rest
            key = seed, rep, target, method
            assert key not in data and len(v)==129 and v==sorted(v) and v[0]>0
            data[key] = v
    assert set(work) == set(seeds)
    assert set(data) == set(product(seeds,range(6),targets,names))
    samples[policy,kind] = data


def summarize(data, target):
    def per_seed(method, value, baseline=None):
        def measure(s, r):
            x = value(data[s,r,target,method])
            return x if baseline is None else x-value(data[s,r,target,baseline])
        return [median(measure(s,r) for r in range(6)) for s in seeds]

    def total(v):
        return v[-1]

    def repair(v):
        return v[-1]-v[0]

    rows = []
    for method, label in names.items():
        base = 'peer' if method in ('peer','typedpeer') else 'stock'
        times = [median(per_seed(method, fn))/1000 for fn in (total,lambda v:v[0],repair)]
        paired = median(per_seed(method,repair,base))/1000
        wins = sum(x<0 for x in per_seed(method,total,'typedpeer'))
        rows.append((times[0], label, times, paired, wins if method!='typedpeer' else '—'))
    return sorted(rows)


out = ['# Equality trials through edit 128', '', '[Methods and findings](README.md)', '',
       'Times are in ms. Lower is better. Each column takes the median over six rotations '
       'and then three seeds. Session includes opening and repairs. Independent medians '
       'can differ from their sum. Repair change pairs each rotation with the unmodified '
       'client of the same library. Negative means faster. Wins count seeds where the '
       'median paired session difference against typed Incremental was strictly negative.', '']
for target, title in zip(targets, ('Chrome after js_of_ocaml','Native OCaml')):
    out.extend(['## '+title, ''])
    for p,k in jobs:
        out.extend([f'### {p.title()} · {k}', '',
                    '| Client | Session | Opening | Repairs | Repair change | Wins vs typed Incremental (of 3) |',
                    '|---|---:|---:|---:|---:|---:|'])
        for _, label, (t,o,r), delta, wins in summarize(samples[p,k],target):
            out.append(f'| {label} | {t:.2f} | {o:.2f} | {r:.2f} | {delta:+.2f} | {wins} |')
        out.append('')
(root/'results.md').write_text('\n'.join(out))
