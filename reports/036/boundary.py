"""Reproduce the reader comparison from the five-route job logs."""
import csv
import json
from pathlib import Path
from statistics import median
import ast

here = Path(__file__).resolve().parent
labels = {'scope100':'100k · eight','reach':'100k · Reach','scope':'50k · eight','single':'50k · one'}
seeds = [17,42,73]
engines = ['peer','local','export','standing','direct']
samples = {}
checks = {}
for filename in ('occasional','boundary'):
    for line in (here/(filename+'.log')).read_text().splitlines():
        if line.startswith('VERIFIED '):
            _,case,rt,seed,counts = line.split(maxsplit=4)
            for k,v in ast.literal_eval(counts).items():
                if k!='0':
                    assert checks.setdefault((case,seed,k),v)==v and v>0
        elif filename=='boundary':
            assert line.startswith('PANEL ')
            case,rt,seed,i,engine,period,start,early,later = json.loads(line[6:])
            key = case,rt,seed,i,engine,int(period)
            assert key not in samples and min(start,early,later)>0
            samples[key] = start,early,later,start+early,start+early+later
assert len(samples)==2400 and len(checks)==24
rows=[]
def measure(engine):
    per_seed=[]
    for seed in seeds:
        runs=[samples[case,rt,seed,i,engine,period] for i in range(10)]
        per_seed.append([median(v)/1000 for v in zip(*runs)])
    totals=[median(v) for v in zip(*per_seed)]
    rows.append([case,rt,period,engine,*totals,*[v[2] for v in per_seed]])
    return totals[2]
table=[]
for rt,title in [('chrome','Chrome'),('native','Native')]:
    for case,label in labels.items():
        for period in (33,9):
            times = [measure(engine) for engine in engines]
            cells = [f'<td>{times[0]:.3f}</td>']
            for t in times[1:]:
                diff=100*(t/times[0]-1)
                mark=' <b>over</b>' if diff>5 else ''
                cells.append(f'<td>{t:.3f}<br>{diff:+.1f}%{mark}</td>')
            print(rt,case,period,*(round(100*(t/times[0]-1),1) for t in times[1:]))
            table.append(f'<tr><th>{title} · {label} · {period}</th>'+''.join(cells)+'</tr>')
with (here/'boundary.csv').open('w',newline='') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow('case runtime period engine open_ms first128_ms next1024_ms session128_ms session1152_ms next1024_s17 next1024_s42 next1024_s73'.split())
    w.writerows(rows)
path=here/'index.html'
s=path.read_text()
a=s.index('<tbody id="boundary-rows">')+len('<tbody id="boundary-rows">')
b=s.index('</tbody>',a)
path.write_text(s[:a]+'\n'+'\n'.join(table)+'\n'+s[b:])
