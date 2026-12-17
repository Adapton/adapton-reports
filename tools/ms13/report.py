"""Compare fixed checkpoints and the paired K settings of Report 012."""
import csv
import json
import sys
from statistics import median
from pathlib import Path

here = Path(__file__).resolve().parent
old = here.parent / 'ms12'
sys.path.insert(0, str(old))
from collect import projections, checkpoints, LEVELS

reports = here.parents[1] / 'reports'
source = json.loads((old/'sources.json').read_text())
names = dict(ts='TypeScript', py='Python', jl='Julia', scala='Scala', ex='Elixir',
             swift='Swift', hs='Haskell', rkt='Racket', mo='Motoko', ml='OCaml',
             lean='Lean 4', rs='Rust', fumola='Fumola')
base = 'https://github.com/Adapton/adapton-reports/blob/main/tools/'
data = {name: [] for name in names.values()}


def add(k, label, kind, x, counts, lines, guide):
    assert len(counts) == len(lines) == 3 and all(len(y)==len(x) and min(y)>0 for y in lines)
    keys = ('Fresh','Before','After')
    model = kind == 'model'
    data[names[k]].append(dict(label=label, kind=kind, x=x, guide=guide,
        y=dict(zip(keys, lines)), values=dict(zip(keys, counts)), driver=source[k],
        url=base+('ms12/raw/'+k+'.jsonl' if model else 'ms13/raw/'+k+'-before.csv'),
        after=base+('ms12/removals.py' if model else 'ms13/raw/'+k+'-after.csv'),
        code=base+('ms12/collect.py' if model else 'ms13/patches/'+k+'.patch')))


def blocks(k,raw=here/'raw'):
    lean = k == 'lean'
    group = {}
    for version in ('before','after'):
        with (raw/f'{k}-{version}.csv').open() as f:
            rows = [{a:int(b) for a,b in r.items()} for r in csv.DictReader(f)]
        assert len(rows) == 120
        group[version] = rows
    fields = ['size','edits','seed'] if lean else ['size','edits','round','rotation']
    assert [[r[a] for a in fields] for r in group['before']] == [[r[a] for a in fields] for r in group['after']]
    guide = dict(ts='Grow the merge array → allocate its final length once.',
                 py='Stream two runs with heapq.merge → sort the joined runs in native code and trim.',
                 lean='Name subtrees from eight values → start at sixteen.').get(k,
                 'Sort one 256-value cell per leaf → sort four cells together per leaf.')
    for p in checkpoints(k):
        n = p['values']['Fresh']
        def line(col, versions):
            result = []
            for x in p['x']:
                samples = []
                for v in versions:
                    rs = [r for r in group[v] if r['size']==n and r['edits']==x]
                    assert sorted(r['seed'] if lean else r['round']+10 for r in rs)==[11,12,13,14,15]
                    samples.extend(r[col] for r in rs)
                assert min(samples)>0
                result.append(median(samples)/1e6)
            return result
        fresh = line('fresh_ns' if lean else 'sort_ns',group)
        for demand,col in ([('All','dcg_ns')] if lean else [('All','all_ns'),('First 256','one_ns'),('10%','tenth_ns')]):
            add(k, p['label']+' · '+demand,p['kind'],p['x'],[n]+[p['values'][demand]]*2,
                [fresh,line(col,['before']),line(col,['after'])],guide)


def removals(k):
    # Pair the two measured levels per size. Use one pooled full-sort baseline.
    panels = projections(k)
    rows = [json.loads(s) for s in (old/'raw'/f'{k}.jsonl').read_text().splitlines()]
    for fine,coarse in zip(panels[::2],panels[1::2],strict=True):
        n = coarse['values']['Fresh']
        assert fine['values']['Fresh']==n
        fresh = median(r['plain'] for r in rows if r['n']==n)/1000
        guide = f"Removal model from Report 012. {coarse['chunks']} → {fine['chunks']} input chunks."
        for d in ['All','First chunk','2%','10%','25%','50%']:
            label = coarse['label']+' → '+fine['label'].split(' · ')[1]+' · '+d
            counts = [n,coarse['values'][d],fine['values'][d]]
            warning = ' Prefix lengths differ. Compare All for equal output.' if counts[1]!=counts[2] else ''
            add(k,label,'model',fine['x'],counts,
                [[fresh*(x+1) for x in fine['x']],coarse['y'][d],fine['y'][d]],guide+warning)


for k in names:
    (removals if k in LEVELS else blocks)(k)
assert sum(map(len,data.values())) == 160

def annotate_typescript():
    with (here/'raw/ts-repeat.csv').open() as f:
        repeats = list(csv.DictReader(f))
    with (here/'raw/ts-work.csv').open() as f:
        work = {(int(r['n']), int(r['edits']),r['demand']): (int(r['merges']),int(r['elements']))
                for r in csv.DictReader(f)}
    assert len(repeats)==640 and len(work)==36
    for p in data['TypeScript']:
        n = p['values']['Fresh']
        d = p['label'].split(' · ')[1]
        field = {'All':'all_ns','First 256':'one_ns','10%':'tenth_ns'}[d]
        init, first = work[n,0,d], work[n,1,d]
        ratios = []
        for pair in range(8):
            def sample(v):
                rows = [r for r in repeats if int(r['n'])==n and int(r['pair'])==pair
                        and int(r['edits'])==16 and r['variant']==v]
                assert sorted(int(r['seed']) for r in rows)==[11,12,13,14,15]
                return median(int(r[field]) for r in rows)
            ratios.append(sample('after')/sample('before'))
        p['probe'] = (f"Build · {init[0]} merges emit {init[1]:,} values. "
                      f"First repair · {first[0]-init[0]} merges emit {first[1]-init[1]:,}. "
                      f"At 16 edits After won {sum(r<1 for r in ratios)} of 8 repeat pairs "
                      f"(median After / Before {median(ratios):.2f}×).")


annotate_typescript()

def annotate_history():
    with (here/'raw/history.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==120
    for k in ('ts','py'):
        for p in data[names[k]]:
            n,cap = p['values']['Fresh'],p['values']['Before']
            sample = [r for r in rows if r['port']==k and int(r['size'])==n and int(r['cap'])==cap]
            assert sorted(int(r['seed']) for r in sample)==[11,12,13,14,15]
            assert all(r['outputs']=='17' and len(r['before_sha256'])==64 and
                       r['before_sha256']==r['after_sha256'] for r in sample)
            def count(key):
                values = [int(r[key]) for r in sample]
                assert min(values)>0
                return f'{min(values):,}' if min(values)==max(values) else f'{min(values):,}–{max(values):,}'
            p['history'] = (f"DCG history matched in all five runs through edit 16. "
                            f"Per run · {count('events')} events, {count('nodes')} node records "
                            f"and {count('edges')} edge records.")


annotate_history()

from local.panels import extend
extend(data,names,blocks,base,source)

title = 'Why does a merge sort miss its crossover?'
subtitle = 'Measuring local optimizations and checking DCG histories across thirteen languages'
css = (reports/'010/index.html').read_text().split('<style>')[1].split('</style>')[0]
page = (here/'body.html').read_text().replace('TITLE',title).replace('SUBTITLE',subtitle).replace('STYLE',css)
p = data['OCaml'][0]
preview = ''
scale = 240 / max(map(max,p['y'].values()))
for color,y in zip(['#d65363','#008877','#3288d6'],p['y'].values()):
    points = ' '.join(f'{85+x*40},{295-v*scale:.2f}' for x,v in zip(p['x'],y))
    preview += f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="6"/>'
page = page.replace('PREVIEW',preview).replace('SCRIPT',(here/'plot.js').read_text().replace('DATASET',json.dumps(data,ensure_ascii=False)))
(reports/'013/index.html').write_text(page)
path = reports/'series.json'
entries = [e for e in json.loads(path.read_text()) if e['n']!=13]
entries.append(dict(n=13,wip=True,title=title,subtitle=subtitle,date='2026-12-17',kind='Implementation study',
    blurb='Compare merge-sort timings before and after local changes. Explore which changes saved time while preserving the recorded DCG history.'))
path.write_text(json.dumps(entries,indent=2,ensure_ascii=False)+'\n')
