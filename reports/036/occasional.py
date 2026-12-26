"""Validate the four job logs, aggregate within each seed, refresh Report 036."""
import csv
import json
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
labels = {'scope100':'100k · eight names','reach':'100k · Reach','scope':'50k · eight names','single':'50k · one name'}
seeds = [17,42,73]
periods = [0,33,9]
engines = ['peer','standing']
samples = {}
verified = set()
for line in (here/'occasional.log').read_text().splitlines():
    if line.startswith('VERIFIED '):
        _,case,rt,seed,*counts = line.split()
        verified.add((case,rt,int(seed)))
    else:
        assert line.startswith('PANEL ')
        case,rt,seed,i,engine,period,start,early,later = json.loads(line[6:])
        key = case,rt,seed,i,engine,int(period)
        assert key not in samples and min(start,early,later)>0
        samples[key] = start,early,later,start+early,start+early+later
assert len(samples)==864 and len(verified)==24
rows=[]
def measure(engine,period):
    per_seed=[]
    for seed in seeds:
        assert (case,rt,seed) in verified
        runs=[samples[case,rt,seed,i,engine,period] for i in range(6)]
        per_seed.append([median(v)/1000 for v in zip(*runs)])
    totals=[median(v) for v in zip(*per_seed)]
    rows.append([case,rt,period,engine,*totals,*[v[2] for v in per_seed]])
    return totals
table=[]
for rt,title in [('chrome','Chrome'),('native','Native')]:
    for case,label in labels.items():
        cells=[]
        for period in periods:
            jsi,standing=[measure(engine,period) for engine in engines]
            delta = 100*(standing[2]/jsi[2]-1)
            print(rt,case,period,*(round(100*(b/a-1),1) for a,b in zip(jsi,standing)))
            mark = ' <b>over</b>' if delta>5 else ''
            cells.append(f'<td>{standing[2]:.3f} / {jsi[2]:.3f}<br>{delta:+.1f}%{mark}</td>')
        table.append(f'<tr><th>{title} · {label}</th>'+''.join(cells)+'</tr>')
with (here/'occasional.csv').open('w',newline='') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow('case runtime period engine open_ms first128_ms next1024_ms session128_ms session1152_ms next1024_s17 next1024_s42 next1024_s73'.split())
    w.writerows(rows)
path=here/'index.html'
s=path.read_text()
a=s.index('<tbody id="occasional-rows">')+len('<tbody id="occasional-rows">')
b=s.index('</tbody>',a)
path.write_text(s[:a]+'\n'+'\n'.join(table)+'\n'+s[b:])
