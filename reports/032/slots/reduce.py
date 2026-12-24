"""Validate the private slot trial and regenerate paired and absolute timings."""
from itertools import product
import json
from pathlib import Path
from statistics import median

root = Path(__file__).resolve().parent
targets = ('chrome', 'native')
seeds = (17, 42, 73)
clients = dict(direct='Direct', bits='Bits', labelled='Labelled',
               slots='Slots', slotbits='SlotBits', peer='Incremental')
jobs = list(product((1, 8), (8, 32, 128, 512)))


def load(k, width):
    times, counts = {}, {}
    for line in (root/f'{width}-{k}.txt').read_text().splitlines():
        tag, record = line.split(' ', 1)
        if tag == 'Chrome':
            continue
        w, s, seed, *rest = json.loads(record)
        assert (w, s) == (width, k)
        if tag == 'COUNTS':
            m, rows = rest
            assert (seed, m) not in counts and len(rows) == 129
            assert rows[0][3] == 16*(width+1)
            assert rows[0][0] == (16*(width+1) if m in ('direct','bits') else 16)
            for c in rows[1:]:
                assert len(c) == 11 and c[:5] == [0]*5
                assert c[5] == c[9] == 16*k
            counts[seed, m] = rows
        else:
            assert tag == 'TRACE'
            r, target, m, v, (built,) = rest
            key = seed, r, target, m
            assert key not in times and len(v) == 129 and 0 <= built <= v[0] and v == sorted(v)
            changed = sum(v[i]-v[i-1] for i in range(8, 129, 8))
            repairs = v[-1]-v[0]
            times[key] = (v[-1], built, v[0]-built, v[0], repairs, repairs-changed, changed)
    assert set(counts) == set(product(seeds, clients.keys()-{'peer'}))
    for seed in seeds:
        for m in ('slots','slotbits','labelled'):
            actual, baseline = counts[seed,m], counts[seed,'direct']
            assert actual[0][1:] == baseline[0][1:] and actual[1:] == baseline[1:]
        assert counts[seed, 'direct'] == counts[seed, 'bits']
    assert set(times) == set(product(seeds, range(6), targets, clients))
    return times


samples = {job: load(*job) for job in jobs}


def measure(m, col, base=None):
    def value(seed, r):
        a = data[seed, r, target, m][col]
        return a if base is None else a-data[seed, r, target, base][col]
    return [median(value(seed, r) for r in range(6)) for seed in seeds]


out = ['# Private slots through batch 128', '', '[Method and interpretation](README.md)', '',
       'All times are ms across 16 rows. Lower is better. Session covers construction, first '
       'demand and 128 batches. Opening includes construction and first demand. Stable and '
       'changed cover 112 and 16 batches respectively. Each column takes a median across six '
       'rotations and then three seeds. Independent medians need not sum.', '']
pairs = [('slots', 'direct'), ('slotbits', 'bits'), ('labelled','bits'),
         ('slotbits', 'labelled'), ('slots', 'peer'), ('slotbits', 'peer')]
for target, title in zip(targets, ['Chrome after js_of_ocaml', 'Native OCaml']):
    out.extend(['## '+title, '', '### Cumulative time', '',
                '| Edits per row | Width | '+' | '.join(clients.values())+' |',
                '|'+'---:|'*8])
    for (k,w), data in samples.items():
        out.append(f'| {k} | {w} | '+' | '.join(f'{median(measure(m,0))/1000:.3f}' for m in clients)+' |')
    for col, metric in [(0, 'session'), (1, 'construction'), (4, 'repair')]:
        out.extend(['', f'### Paired {metric} differences', '',
                    'Subtract the second client within each rotation. Negative favors the first. '
                    'Parentheses count seeds with a strictly negative median difference.', '',
                    '| Edits | Width | '+' | '.join(clients[a]+' vs '+clients[b] for a,b in pairs)+' |',
                    '|'+'---:|'*8])
        for (k,w), data in samples.items():
            cells = []
            for a,b in pairs:
                d = measure(a,col,b)
                cells.append(f'{median(d)/1000:+.3f} ({sum(x<0 for x in d)}/3)')
            out.append(f'| {k} | {w} | '+' | '.join(cells)+' |')
    for (k,w), data in samples.items():
        out.extend(['', f'### {k} of {w} positions edited per row', '',
                    '| Client | Session | Construction | First demand | Opening | Repairs | Stable | Changed |',
                    '|---|'+'---:|'*7])
        for m in sorted(clients, key=lambda m: median(measure(m,0))):
            out.append('| '+clients[m]+' | '+' | '.join(f'{median(measure(m,i))/1000:.3f}' for i in range(7))+' |')
        out.extend(['', 'Paired SlotBits minus Incremental repair differences in ms for seeds 17, 42 and 73, '
                    'respectively, are '+', '.join(f'{d/1000:+.3f}' for d in measure('slotbits',4,'peer'))+'.'])
    out.append('')
(root/'results.md').write_text('\n'.join(out))
