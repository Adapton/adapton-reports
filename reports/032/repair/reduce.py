"""Validate complete traces. Generate the endpoint tables from the raw samples."""
import json
from itertools import product
from pathlib import Path
from statistics import median
import sys

names = {'values':'Values','tagged':'Tagged','projected':'Projected','peer':'Incremental',
         'projected-cut':'Projected + last use','peer-cut':'Incremental + last use'}
seeds = (17,42,73)
targets = ('chrome','native')
widths = (1,8,64,512)


def validate(data,width):
    expected = set()
    checked = set()
    for kind in (['omit','rename'] if width>8 else ['omit']):
        ms = list(names) if kind=='rename' else list(names)[:4]
        expected.update(product([width],[kind],seeds,range(len(ms)),targets,ms))
        checked.update(product([width],[kind],seeds,ms))
    for *key,v in data['time']:
        expected.remove(tuple(key))
        assert v[0]>0 and v==sorted(v) and len(v)==129
    scan_counts = {}
    for *key,chunks,slots in data['work']:
        checked.remove(tuple(key))
        assert chunks>=128 and slots>=chunks
        w,kind,seed,method=key
        group=(w,kind,seed,method.endswith('-cut'))
        assert scan_counts.setdefault(group,(chunks,slots))==(chunks,slots)
    assert not expected and not checked


def load(width):
    data = json.loads(Path(f'{width}.json').read_text())
    validate(data,width)
    return data


def collect(width,path):
    assert width in widths
    data = {'time':[], 'work':[]}
    for row in Path(path).read_text().splitlines():
        if row.startswith('TRACE '):
            data['time'].append(json.loads(row[6:]))
        if row.startswith('WORK '):
            _,w,k,s,m,chunks,slots,*_ = row.split()
            data['work'].append([int(w),k,int(s),m,int(chunks),int(slots)])
    validate(data,width)
    Path(f'{width}.json').write_text(json.dumps(data,separators=(',',':'))+'\n')


def reduce(data,kind,target):
    result = {}
    for method in names:
        group = [row for row in data['time'] if row[1]==kind and row[4:6]==[target,method]]
        if not group:
            continue
        by_seed = []
        for seed in seeds:
            runs = [r[-1] for r in group if r[2]==seed]
            by_seed.append([median(f(v) for v in runs)/1000 for f in
                            (lambda x:x[0],lambda x:x[-1]-x[0],lambda x:x[-1]-x[96],lambda x:x[-1])])
        counts = [r[-2:] for r in data['work'] if r[1]==kind and r[3]==method]
        result[method] = [*map(median,zip(*by_seed)),*map(median,zip(*counts))]
    return result


def render():
    out = ['# Scope repairs through edit 128','',
           'Times are cumulative or interval medians in ms. Late repairs cover edits 97–128. '
           'Counts exclude opening. Compare rows within one job and build. '
           'Each column is reduced separately. [Protocol and sources](README.md).']
    for w in widths:
        data=load(w)
        for kind in (['omit','rename'] if w>8 else ['omit']):
            for target in targets:
                label = 'Chrome' if target=='chrome' else 'Native OCaml'
                out += ['',f'## {label} · {w} base names · {kind}', '',
                        '| Client | Opening | All repairs | Late repairs | Session | Chunks checked | Slots scanned |',
                        '|---|---:|---:|---:|---:|---:|---:|']
                rows = reduce(data,kind,target)
                for m,v in sorted(rows.items(), key=lambda x:x[1][3]):
                    out.append('| '+names[m]+' | '+' | '.join(f'{x:.3f}' for x in v[:4])+f' | {v[4]:,} | {v[5]:,} |')
    Path('results.md').write_text('\n'.join(out)+'\n')


if __name__=='__main__':
    if len(sys.argv)>1:
        collect(int(sys.argv[1]),sys.argv[2])
    else:
        render()
