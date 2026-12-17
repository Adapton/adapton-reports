"""Rebuild the merge-sort crossover explorer using only the frozen observations."""
import csv,json
from pathlib import Path
from statistics import median

here=Path(__file__).resolve().parent
reports=here.parents[1]/'reports'
names=dict(ml='OCaml',rs='Rust',lean='Lean 4',fumola='Fumola',hs='Haskell',rkt='Racket',
           mo='Motoko',ts='TypeScript',py='Python',scala='Scala',swift='Swift',jl='Julia',ex='Elixir')
sources=json.loads((here/'sources.json').read_text())
data={}
for key,name in names.items():
    panels=data[name]=[]
    if key in ('rs','fumola'):
        for panel in sources[key]:
            methods=['Fresh','Tree fresh','First chunk','2%','10%','25%','50%','All']
            panels.append(dict(label=panel['label'],url=panel['url'],kind='model',x=[0,8],
                               y=dict(zip(methods,panel['endpoints'],strict=True))))
        continue
    with (here/'raw'/f'{key}.csv').open() as f:
        rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
    lean=key=='lean'
    fields={'Fresh':'fresh_ns','All':'dcg_ns'} if lean else {'Fresh':'sort_ns','First 256':'one_ns','10%':'tenth_ns','All':'all_ns'}
    assert len(rows)==120
    for size in sorted({r['size'] for r in rows}):
        x=[0,1,2,4,8,16]
        y={k:[] for k in fields}
        for edit in x:
            group=[r for r in rows if r['size']==size and r['edits']==edit]
            assert sorted(r['seed'] if lean else r['round']+10 for r in group)==[11,12,13,14,15]
            for label,field in fields.items():
                assert all(r[field]>0 for r in group)
                y[label].append(median(r[field] for r in group)/1e6)
        panels.append(dict(label=f'{size:,}',url=sources[key],kind='lean' if lean else 'blocks',x=x,y=y))
assert sum(map(len,data.values()))==56
css=(reports/'010/index.html').read_text().split('<style>')[1].split('</style>')[0]
title='When does a merge sort recover its first-run cost?'
subtitle='Cumulative sorting time across thirteen languages and 56 input settings'
page=(here/'body.html').read_text().replace('TITLE',title).replace('SUBTITLE',subtitle).replace('STYLE',css)
preview=''
first=data['OCaml'][0]
for color,y in zip(['#d65363','#008877','#3288d6','#c27c18'],first['y'].values()):
    pts=' '.join(f'{70+x*39},{305-v*20:.2f}' for x,v in zip(first['x'],y))
    preview+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="6"/>'
page=page.replace('PREVIEW',preview)
page=page.replace('SCRIPT',(here/'plot.js').read_text().replace('DATASET',json.dumps(data,ensure_ascii=False)))
(reports/'012/index.html').write_text(page)
path=reports/'series.json'
entries=[e for e in json.loads(path.read_text()) if e['n']!=12]
entries.append(dict(n=12,wip=True,title=title,subtitle=subtitle,date='2026-12-17',kind='Implementation study',
    blurb='Compare a fresh sort with incremental merge sort after each edit. Explore a prefix or demand every element. The measured curves can cross more than once.'))
path.write_text(json.dumps(entries,indent=2,ensure_ascii=False)+'\n')
