"""Validate checkpoints, ordering changes and counts. Generate session tables."""
from itertools import product
import json
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parent
targets = ('chrome', 'native')
seeds = (17, 42, 73)
clients = dict(slots='Slots', sole='Sole', slotbits='SlotBits', solebits='SoleBits', peer='Incremental')
jobs = list(product((1, 8), (8, 32, 128, 512)))


def load(k, width):
    times, counts, leads = {}, {}, {}
    for line in (root/f'{width}-{k}.txt').read_text().splitlines():
        tag, record = line.split(' ', 1)
        if tag == 'Chrome':
            continue
        w, s, *rest = json.loads(record)
        assert (w, s) == (width, k)
        if tag == 'COUNTS':
            seed, m, opening, row, n = rest
            assert (seed,m) not in counts and n == 8192
            assert opening[:4] == [16,0,16*(width+1),16*(width+1)]
            scans = 0 if m.startswith('sole') else 16*k
            assert row == [0,0,0,0,0,16*k,16*k,0,0,scans,0]
            counts[seed,m] = row
        elif tag == 'LEADS':
            env, m, runs = rest
            assert (env,m) not in leads and runs[0][0] == 0
            assert all(0 <= i <= 8192 and a in (-1,0,1) for i,a in runs)
            assert all(i<j and a!=b for (i,a),(j,b) in zip(runs,runs[1:]))
            leads[env,m] = runs
        else:
            assert tag == 'TRACE'
            seed, r, env, m, v, (built,) = rest
            key = seed,r,env,m
            assert key not in times and len(v)==65 and 0 <= built <= v[0] and v==sorted(v)
            times[key] = v
    assert set(counts)==set(product(seeds,clients.keys()-{'peer'}))
    assert set(times)==set(product(seeds,range(5),targets,clients))
    assert set(leads)==set(product(targets,clients.keys()-{'peer'}))
    return times,leads


samples = {job: load(*job) for job in jobs}


def measure(m, batch, base=None):
    def value(seed,r):
        a = data[seed,r,target,m][batch//128]
        return a if base is None else a-data[seed,r,target,base][batch//128]
    return [median(value(seed,r) for r in range(5)) for seed in seeds]


def total(m,batch):
    return median(measure(m,batch))


out = ['# Long sessions', '', '[Method and interpretation](README.md)', '',
       'Cumulative ms for all 16 rows, including construction. Lower is better. '
       'Each column takes a median over five rotations, then three seeds.', '']
pairs = [('sole','slots'), ('solebits','slotbits'), ('slots','peer'), ('sole','peer'),
         ('slotbits','peer'), ('solebits','peer')]
for target, title in zip(targets, ['Chrome after js_of_ocaml', 'Native OCaml']):
    out.extend(['## '+title, ''])
    for batch in (8192,1024,128):
        out.extend([f'### Through batch {batch:,}', '',
                    '| Edits per row | Width | '+' | '.join(clients.values())+' |',
                    '|'+'---:|'*7])
        for (k,w),(data,leads) in samples.items():
            out.append(f'| {k} | {w} | '+' | '.join(f'{total(m,batch)/1000:.3f}' for m in clients)+' |')
        out.append('')
    out.extend(['### Final uninterrupted lead', '',
                'Each cell identifies the lower median curve at batch 8,192 and the start '
                'of its final strict lead over the other curve. A means the Adapton client '
                'in that column. I means Incremental. Zero is the first answer. Ties break a lead.', '',
                '| Edits | Width | Slots | Sole | SlotBits | SoleBits |', '|'+'---:|'*6])
    for (k,w),(data,leads) in samples.items():
        cells = []
        for m in list(clients)[:-1]:
            runs = leads[target,m]
            for b in range(0,8193,128):
                a, p = total(m,b), total('peer',b)
                assert max(x for x in runs if x[0]<=b)[1] == (a>p)-(a<p)
            i,sign = runs[-1]
            cells.append(('A ' if sign<0 else 'I ')+str(i) if sign else 'tie')
        out.append(f'| {k} | {w} | '+' | '.join(cells)+' |')
    out.extend(['', '### Paired differences at batch 8,192', '',
                'Subtract the second client within each rotation. Negative ms favor the first. '
                'Parentheses count seeds with a strictly negative median difference.', '',
                '| Edits | Width | '+' | '.join(clients[a]+' vs '+clients[b] for a,b in pairs)+' |',
                '|'+'---:|'*8])
    for (k,w),(data,leads) in samples.items():
        cells = []
        for a,b in pairs:
            d = measure(a,8192,b)
            cells.append(f'{median(d)/1000:+.3f} ({sum(x<0 for x in d)}/3)')
        out.append(f'| {k} | {w} | '+' | '.join(cells)+' |')
    out.append('')
(root/'results.md').write_text('\n'.join(out))
