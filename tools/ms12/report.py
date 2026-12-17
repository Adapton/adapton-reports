"""Rebuild the merge-sort crossover explorer using only the frozen observations."""
import json
from pathlib import Path
from collect import checkpoints, projections, LEVELS

here=Path(__file__).resolve().parent
reports=here.parents[1]/'reports'
names=dict(ml='OCaml',rs='Rust',lean='Lean 4',fumola='Fumola',hs='Haskell',rkt='Racket',
           mo='Motoko',ts='TypeScript',py='Python',scala='Scala',swift='Swift',jl='Julia',ex='Elixir')
data={name: projections(key) if key in LEVELS else checkpoints(key) for key,name in names.items()}
assert sum(map(len,data.values()))==56
sources=json.loads((here/'sources.json').read_text())
assert set(sources)==set(names)
for key,name in names.items():
    for panel in data[name]:
        panel['driver']=sources[key]
css=(reports/'010/index.html').read_text().split('<style>')[1].split('</style>')[0]
title='When does a merge sort recover its first-run cost?'
subtitle='Cumulative sorting time across thirteen languages and 56 input settings'
page=(here/'body.html').read_text().replace('TITLE',title).replace('SUBTITLE',subtitle).replace('STYLE',css)
python=data['Python'][0]['y']
for label,token in [('First 256','FIRST256'),('10%','TENTH'),('All','FULLRUN'),('Fresh','SCRATCH')]:
    page=page.replace(token, f'{python[label][-1]:.2f}')
preview=''
scale=235/max(map(max,data['OCaml'][0]['y'].values()))
first=data['OCaml'][0]
for color,y in zip(['#d65363','#008877','#3288d6','#c27c18'],first['y'].values()):
    pts=' '.join(f'{70+x*39},{305-v*scale:.2f}' for x,v in zip(first['x'],y))
    preview+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="6"/>'
page=page.replace('PREVIEW',preview)
page=page.replace('SCRIPT',(here/'plot.js').read_text().replace('DATASET',json.dumps(data,ensure_ascii=False)))
(reports/'012/index.html').write_text(page)
path=reports/'series.json'
entries=[e for e in json.loads(path.read_text()) if e['n']!=12]
entries.append(dict(n=12,wip=True,title=title,subtitle=subtitle,date='2026-12-17',kind='Implementation study',
    blurb='Compare a fresh sort with incremental merge sort after each edit. Explore a prefix or demand every element. The measured curves can cross more than once.'))
path.write_text(json.dumps(entries,indent=2,ensure_ascii=False)+'\n')
