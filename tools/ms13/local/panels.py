"""Add experiments that hold the DCG fixed, with per-setting evidence."""
import csv
import json
from itertools import accumulate
from pathlib import Path
from statistics import median

raw = Path(__file__).parent/'raw'
guide = {
 'ml': 'Use a preallocated array and copy the remaining run with Array.blit.',
 'hs': 'Fuse the prefix limit into the recursive list merge.',
 'rkt': 'Reuse an immutable tail when it fits inside the remaining prefix.',
 'ex': 'Share a list tail if its length fits the remaining demand.',
 'scala': 'Hint the vector size and append a slice once one input runs out.',
 'swift': 'Append the remaining slice after one child runs out.',
 'mo': 'Read both child lengths once outside the merge loop.',
 'jl': 'Use QuickSort for each integer leaf instead of the default sort.',
 'lean': 'Compare two singleton inputs directly inside the existing subtree.',
 'rs': 'Keep the spare capacity of completed chunk vectors.',
 'fumola': 'Sort two items directly before recursing on longer arrays.',
}


def repeat(rows, n, col):
    def pair(i, field):
        def sample(v):
            selected = [r for r in rows if int(r['size'])==n and int(r['pair'])==i and r['version']==v]
            assert sorted(int(r['seed']) for r in selected)==[11,12,13,14,15]
            return median(int(r[field]) for r in selected)
        return sample('after')/sample('before')
    ratios = [pair(i,col) for i in range(4)]
    control = [pair(i,'fresh') for i in range(4)]
    return (f"Edit 16 repeats · After won {sum(v<1 for v in ratios)} of 4 pairs. "
            f"Median After / Before {median(ratios):.2f}×. "
            f"Unchanged Fresh ratio {median(control):.2f}×.")


def history(counts):
    e,n,d = counts
    assert min(counts)>0
    return f'{e:,} events, {n:,} node records and {d:,} edge records.'


def extend(data, names, blocks, base, source):
    root = base+'ms13/local/'
    for k, change in guide.items():
        previous = data[names[k]]
        data[names[k]] = new = []
        if k in ('rs','fumola'):
            traces = json.loads((raw/f'{k}.json').read_text())
            assert [r['name'] for r in traces]==['mergesort-tree','mergesort-list']
            for r in traces:
                assert len(r['digests'])==2 and len(set(r['digests']))==1 and len(r['digests'][0])==64
                y = {}
                for label,series in zip(['Before','After'],r['us'],strict=True):
                    assert len(series)==5 and all(len(s)==25 and min(s)>=0 for s in series)
                    y[label] = [median(col)/1000 for col in zip(*(accumulate(s) for s in series))]
                path = 'src/level_tree.rs' if k=='rs' else 'fumola/collections/levelTree.fumola'
                rev = source[k].split('/src/bin/')[0] if k=='rs' else 'https://github.com/Adapton/fumola/blob/daf6822fe8d9c21b8d0194f995958f686c8e679d'
                new.append(dict(kind='trace',label='300 · '+r['name']+' · All',x=list(range(25)),y=y,
                    values=dict(Before=300,After=300),guide=change+' Timed DCG spans only. Full output after every edit.',
                    history='Matched each other and the v6 fixture through edit 24. '+history(r['counts']),
                    url=root+f'raw/{k}.json',driver=rev+'/'+path,after=root+'named.py',code=root+f'patches/{k}.patch'))
        else:
            blocks(k,raw)
            logs = json.loads((raw/f'{k}-history.json').read_text())
            with (raw/f'{k}-repeat.csv').open() as f:
                repeats = list(csv.DictReader(f))
            assert len(logs)==len(new)*5 and len(repeats)==160
            for p in new:
                n,c = p['values']['Fresh'],p['values']['After']
                group = [r for r in logs if r[0]==n and r[2]==c]
                assert sorted(r[1] for r in group)==[11,12,13,14,15]
                assert all(a==b and len(a)==64 for *_,a,b in group)
                counts, = {tuple(r[3:6]) for r in group}
                col = 'all' if c==n else 'first' if c==256 else 'tenth'
                p.update(guide=change, history='Five matching histories through edit 16. Each recorded '+history(counts),
                    url=root+f'raw/{k}-before.csv',after=root+f'raw/{k}-after.csv',code=root+f'patches/{k}.patch',
                    evidence=root+f'raw/{k}-history.json',repfile=root+f'raw/{k}-repeat.csv',probe=repeat(repeats,n,col))
                if k=='jl':
                    p['driver']=p['driver'].replace('merge.jl','main.jl')
        for p in previous:
            p['experiment'] = 'Change K' if k in ('rs','fumola') else 'Change graph granularity'
        new.extend(previous)
    assert sum(map(len,data.values()))==264
