"""Regenerate fixed reduction results after validating the full run matrix."""
from itertools import product
import json
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parent
targets = ('chrome','native')
seeds = (17,42,73)
clients = dict(fixed='Fixed',settled='Settled',indexed='Indexed',tree='Fixed tree',peer='Incremental',treepeer='Incremental tree')
jobs = list(product((1,8),(8,32,128,512)))
samples = {}
for k,width in jobs:
    times,counts = {},{}
    for line in (root/f'{width}-{k}.txt').read_text().splitlines():
        tag,record = line.split(' ',1)
        if tag == 'Chrome':
            continue
        w,s,seed,*rest = json.loads(record)
        assert (w,s)==(width,k)
        if tag=='COUNTS':
            m,rows = rest
            assert (seed,m) not in counts and len(rows)==129
            assert rows[0][3]==16*(2*width-1 if m=='tree' else width+1)
            for step,c in enumerate(rows[1:],1):
                assert len(c)==11 and c[3]==0 and c[1]==16*k
                if m=='tree':
                    assert c[5]>=32*k
                    assert (c[4]>16*k if step%8==0 else c[4]==16*k)
                else:
                    assert c[5]==32*k
                    replay = m=='fixed' and step%8==0
                    assert c[4]==16*(k+replay)
                    assert c[2]==(16*(1+width*replay) if m=='fixed' else 0)
            counts[seed,m] = rows
        else:
            assert tag=='TRACE'
            r,target,m,v = rest
            key = seed,r,target,m
            assert key not in times and len(v)==129 and v[0]>0 and v==sorted(v)
            times[key] = v
    assert set(counts)==set(product(seeds,('fixed','settled','indexed','tree')))
    for seed in seeds:
        assert counts[seed,'settled']==counts[seed,'indexed']
    assert set(times)==set(product(seeds,range(6),targets,clients))
    samples[k,width] = times


def metrics(data,target):
    def measure(m,fn,base=None):
        def value(seed,r):
            a = fn(data[seed,r,target,m])
            return a if base is None else a-fn(data[seed,r,target,base])
        return [median(value(seed,r) for r in range(6)) for seed in seeds]

    def session(v):
        return v[-1]

    def repairs(v):
        return v[-1]-v[0]

    def changed(v):
        return sum(v[i]-v[i-1] for i in range(8,129,8))

    def stable(v):
        return repairs(v)-changed(v)

    rows = []
    for m,label in clients.items():
        t = [median(measure(m,fn))/1000 for fn in (session,lambda v:v[0],repairs,stable,changed)]
        dt,dr = [median(measure(m,fn,'fixed'))/1000 for fn in (session,repairs)]
        wins = sum(x<0 for x in measure(m,session,'fixed'))
        rows.append((t[0],label,t,dt,dr,wins if m!='fixed' else '—'))
    return sorted(rows)


out = ['# Fixed reductions through batch 128', '', '[Interpretation and method](README.md)', '',
       'Lower times are better. Each timing is in ms for 16 rows together. Stable totals '
       '112 batches whose derived values stay equal. Changed totals the 16 other batches. '
       'Session includes opening. Each column takes a median over six rotations and then '
       'over three seeds. Independent medians need not sum. Changes subtract Fixed within '
       'each rotation. A negative difference favors the row. Wins count seeds with a '
       'strictly negative median paired session difference against Fixed.', '']
for target,title in zip(targets,['Chrome after js_of_ocaml','Native OCaml']):
    out.extend(['## '+title,'','### Cumulative time', '',
                '| Signals per row | Width | Fixed | Settled | Indexed | Fixed tree | Incremental | Incremental tree |',
                '|---:|---:|---:|---:|---:|---:|---:|---:|'])
    groups = {job:metrics(samples[job],target) for job in jobs}
    for (k,w),rows in groups.items():
        times = {label:total for total,label,*_ in rows}
        out.append(f'| {k} | {w} | '+' | '.join(f'{times[name]:.3f}' for name in clients.values())+' |')
    out.extend(['','### Paired comparisons','',
                'Each entry gives the median session difference in ms (first minus second) '
                'and the number of seeds where the first was faster. Negative favors the first.', '',
                '| Signals | Width | Indexed vs Settled | Indexed vs Incremental | Fixed tree vs Fixed | Incremental tree vs Incremental | Fixed tree vs Incremental tree |',
                '|---:|---:|---:|---:|---:|---:|---:|'])
    for (k,w),data in samples.items():
        cells = []
        for a,b in [('indexed','settled'),('indexed','peer'),('tree','fixed'),('treepeer','peer'),('tree','treepeer')]:
            diffs = [median(data[seed,r,target,a][-1]-data[seed,r,target,b][-1]
                            for r in range(6)) for seed in seeds]
            cells.append(f'{median(diffs)/1000:+.3f} ({sum(d<0 for d in diffs)}/3)')
        out.append(f'| {k} | {w} | '+' | '.join(cells)+' |')
    out.append('')
    for (k,w),rows in groups.items():
        out.extend([f'### {k} of {w} positions signaled per row', '',
                    '| Client | Session | Opening | Repairs | Stable | Changed | Session change | Repair change | Wins of 3 |',
                    '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|'])
        for _,label,t,dt,dr,wins in rows:
            out.append('| '+label+' | '+' | '.join(f'{v:.3f}' for v in t)+
                       f' | {dt:+.3f} | {dr:+.3f} | {wins} |')
        out.append('')
(root/'results.md').write_text('\n'.join(out))
