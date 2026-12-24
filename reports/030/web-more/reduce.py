"""Validate Chrome traces and rank clients by the last cumulative reading."""
from pathlib import Path
from statistics import median
import json
from itertools import product

root = Path(__file__).resolve().parent
seeds = [12345,12346,12347]
cases = {'eager':('Reversal · matched',50000,128),'reverse':('Reversal · original',50000,128),'A':('Matrix A',256,32),'B':('Matrix B',256,32),
         'uniform':('Quadtree uniform',100000,128),'clustered':('Quadtree clustered',100000,128),
         'gaussian':('QuickHull Gaussian',50000,32),'disk':('QuickHull disk',50000,32)}
names = dict(eager='Adapton eager',adapton='Adapton',peer='Incremental',structural='Incremental structural')
out = ['# Chrome after js_of_ocaml', '', '[Method and interpretation](README.md)', '',
       'Lower is better. All times are cumulative wall milliseconds or differences of '
       'readings within a run. Session includes opening and every repair. Take a median '
       'across rotations for each seed and then across seeds. Independent medians need '
       'not sum. Rows rank by session. The last column counts seeds on which the original Adapton client '
       'had a strictly lower median session time than that row.', '']
for case,(label,size,steps) in cases.items():
    methods = ['adapton','peer']+(['structural'] if case in ('uniform','clustered') else [])
    if case=='eager': methods.append('eager')
    reps = range(2*len(methods))
    traces,checks = {},{}
    for line in (root/f'{case}-{size}.txt').read_text().splitlines():
        tag,body = line.split(' ',1)
        if tag=='Chrome':
            continue
        c,n,seed,*rest = json.loads(body)
        assert c==('reverse' if case=='eager' else case) and n==size
        if tag=='CHECK':
            ids, = rest
            assert len(ids)==steps//2 and seed not in checks
            assert all(0<=p<(size*size if case in ('A','B') else size) for p in ids)
            checks[seed] = ids
        else:
            assert tag=='WEB'
            rep,m,v = rest
            assert (seed,rep,m) not in traces and len(v)==steps+1 and v[0]>0 and v==sorted(v)
            traces[seed,rep,m] = v
    assert set(checks)==set(seeds)
    assert set(traces)==set(product(seeds,reps,methods))

    def values(m,fn):
        return [median(fn(traces[s,r,m]) for r in reps) for s in seeds]

    def sessions(m):
        return values(m,lambda v:v[-1])

    def position(i):
        return str(divmod(i,size)) if case in ('A','B') else str(i)

    out.extend([f'## {label}', '',
                f'Size {size:,}. For seed 12345 the first removal and restoration affect '
                f'{position(checks[12345][0])}, then the next pair affects {position(checks[12345][1])}. '
                'Indices are zero-based.', '',
                f'| Client | Session at edit {steps} | Opening | Repairs | Adapton wins |',
                '|---|---:|---:|---:|---:|'])
    for m in sorted(methods,key=lambda x:median(sessions(x))):
        wins = sum(a<b for a,b in zip(sessions('adapton'),sessions(m)))
        fields = [median(sessions(m)),median(values(m,lambda v:v[0])),median(values(m,lambda v:v[-1]-v[0]))]
        out.append('| '+names[m]+' | '+' | '.join(f'{x/1e6:.3f}' for x in fields)+' | '+
                   ('—' if m=='adapton' else f'{wins}/3')+' |')
    out.append('')
(root/'results.md').write_text('\n'.join(out))

# Generate the small standalone comparison from the same checked samples.
curves = []
for case,(label,size,steps) in cases.items():
    traces = {}
    for line in (root/f'{case}-{size}.txt').read_text().splitlines():
        if line.startswith('WEB '):
            _,_,seed,rep,m,v = json.loads(line[4:])
            traces[seed,rep,m] = v
    methods = ['adapton','peer']+(['structural'] if case in ('uniform','clustered') else [])
    if case=='eager': methods.append('eager')
    reps = range(2*len(methods))
    rows = {}
    for m in methods:
        name = 'Incremental physical' if m=='peer' and 'structural' in methods else names[m]
        rows[name] = [median(values(m,lambda v:v[i]))/1e6 for i in range(steps+1)]
    curves.append([label,size,steps,rows])
for backend,size,steps,rows in json.loads((root/'topology/curves.json').read_text()):
    curves.append([f'Reversal · {backend} · tree shape',size,steps,rows])
def comparison(folder,label):
    leaves, tables = json.loads((root/folder/'data.json').read_text())
    blocks = []
    for (backend,size,steps,rows), table in zip(leaves,tables,strict=True):
        i = len(curves)
        curves.append([f'Reversal · {backend} · {label}',size,steps,rows])
        blocks.append(f'<h3><a href="#plot" data-i="{i}">{backend} · inspect all edits</a></h3>'
                      '<div class="scroll"><table><thead><tr><th>Client</th><th>Total ms</th>'
                      '<th>Opening ms</th><th>Repairs ms</th><th>Live MB at 0</th>'
                      '<th>Live MB at 128</th><th>Allocated MB</th></tr></thead><tbody>')
        for name,*values in table:
            cells = ''.join(f'<td>{v:.{2 if j<3 else 3}f}</td>' for j,v in enumerate(values))
            blocks.append(f'<tr><th>{name}</th>{cells}</tr>')
        blocks.append('</tbody></table></div>')
    return ''.join(blocks)

template = (root/'page.in').read_text()
template = template.replace('LEAF_TABLES',comparison('leaves','leaf memoization'))
template = template.replace('WIRE_TABLES',comparison('wired','fixed connections'))
template = template.replace('EDGE_TABLES',comparison('edges','edge replay'))
(root/'index.html').write_text(template.replace('CURVE_DATA', json.dumps(curves,separators=(',',':'))))
