"""Validate the timing matrix and build explorer panels from the frozen reruns."""
import csv
import json
from pathlib import Path
from statistics import median
from removals import COUNT, DEMANDS, LEVELS, ROUNDS

ROOT = Path(__file__).resolve().parent
RAW = ROOT/'raw'
URL = 'https://github.com/Adapton/adapton-reports/blob/main/tools/ms12/raw/'
LABELS = ['First chunk','2%','10%','25%','50%','All']


def checkpoints(key):
    lean = key == 'lean'
    fields = {'Fresh':'fresh_ns','All':'dcg_ns'} if lean else {
        'Fresh':'sort_ns','First 256':'one_ns','10%':'tenth_ns','All':'all_ns'}
    with (RAW/f'{key}.csv').open() as f:
        rows = [{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
    assert len(rows) == 120
    panels = []
    for size in ([32,64,128,256] if lean else [4096,8192,16384,32768]):
        x = [0,1,2,4,8,16]
        y = {k:[] for k in fields}
        for edit in x:
            group = [r for r in rows if r['size']==size and r['edits']==edit]
            assert sorted(r['seed'] if lean else r['round']+10 for r in group)==[11,12,13,14,15]
            for label,field in fields.items():
                assert all(r[field]>0 for r in group)
                y[label].append(median(r[field] for r in group)/1e6)
        values = dict.fromkeys(fields,size)
        if not lean:
            values.update({'First 256':256,'10%':size//10})
        panels.append(dict(label=f'{size:,}',url=URL+key+'.csv',kind='lean' if lean else 'blocks',
                           x=x,y=y,values=values))
    return panels


def projections(key):
    rows = [json.loads(s) for s in (RAW/f'{key}.jsonl').read_text().splitlines()]
    assert len(rows) == ROUNDS*len(DEMANDS)*sum(map(len,LEVELS[key].values()))
    panels = []
    for n,levels in LEVELS[key].items():
        for k in levels:
            sample = [r for r in rows if (r['n'],r['K'])==(n,k)]
            assert len({r['chunks'] for r in sample}) == 1
            assert all(r['ok'] and not r['wrong'] and r['exit']==0 and
                       r['shape']=='balanced' and r['cmp']=='nat' and r['sticky_above']==8
                       and len(r['stream_us'])==COUNT+1 and min(r['stream_us'])>0
                       and min(r['build'],r['plain'],r['ptsort'])>0 for r in sample)
            def line(first, step):
                return [first/1000,(first+COUNT*step)/1000]
            y,values = {},{}
            for label,col in [('Fresh','plain'),('Tree fresh','ptsort')]:
                plain = median(r[col] for r in sample)
                y[label] = line(plain,plain)
                values[label] = n
            for label,d in zip(LABELS,DEMANDS,strict=True):
                group = [r for r in sample if r['frac']==d]
                assert sorted(r['round'] for r in group)==list(range(ROUNDS))
                counts = {r['delems'] for r in group}
                assert len(counts)==1 and 0<min(counts)<=n
                values[label] = counts.pop()
                # Index zero is the special root deletion. The other edits
                # each start from the original graph in a scratch scope.
                y[label] = line(median(r['build'] for r in group),
                                median(median(r['stream_us'][1:]) for r in group))
            assert values['All']==n
            panels.append(dict(label=f'{n:,} · K{k}',chunks=sample[0]['chunks'],values=values,
                               url=URL+key+'.jsonl',kind='model',x=[0,COUNT],y=y))
    return panels
