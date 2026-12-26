"""Run in reports/036 with Python 3. Read exact per-session times, in microseconds."""
import csv, gzip, json
from statistics import median
from pathlib import Path
from itertools import product, accumulate

here = Path(__file__).resolve().parent
cases = ['scope100','reach','scope','single']
seeds = [17,42,73]
rows, observed = {}, {}
for case in cases:
    with gzip.open(here/(case+'.log.gz'),'rt') as f:
        for line in f:
            if line.startswith('OBS '):
                name,rt,seed,period,checksum,work=json.loads(line[4:])
                assert name==case and checksum>0
                assert work['newpanel'][:2]==work['peer'][:2]
                assert work['newpanel'][5]==work['peer'][2]==3072
                assert observed.setdefault((case,seed,period),checksum)==checksum
                continue
            if not line.startswith('PATH '):
                continue
            name,rt,seed,trial,engine,period,t=json.loads(line[5:])
            k=(name,rt,seed,trial,engine,period)
            assert name==case and k not in rows and len(t)==3201 and t==sorted(t) and t[0]>0
            rows[k]=t
assert len(rows)==1200 and len(observed)==24
# Lossless deltas in nanoseconds, converted to microseconds for both plots.
for case in cases:
    with gzip.open(here/f'rust-{case}.gz','rt') as f:
        for line in f:
            seed,period,trial,engine,checksum,dt=json.loads(line)
            assert engine in ('standing','peer') and 0 <= trial < 10
            assert observed[case,seed,str(period)]==checksum
            k=(case,'rust',seed,trial,'direct' if engine=='standing' else 'peer',str(period))
            assert k not in rows and len(dt)==3201 and dt[0]>0 and min(dt)>=0
            rows[k]=[n/1000 for n in accumulate(dt)]
assert len(rows)==1680
def curve(c,r,p,e,seed):
    runs=[rows[c,r,seed,i,e,p] for i in range(10 if r=='rust' else 5)]
    return [median(xs) for xs in zip(*runs)]
def stat(c,r,p,e,fn):
    return [median(fn(rows[c,r,s,i,e,p]) for i in range(10 if r=='rust' else 5)) for s in seeds]
def first_last(flags):
    return [next((i for i,v in enumerate(flags) if v),None),
            len(flags)-next((i for i,v in enumerate(reversed(flags)) if not v),len(flags)) if flags[-1] else None]
def pct(a,b):
    return round(100*(a/b-1),3)
out={}
with (here/'crossovers.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('case runtime period first_lead sustained_lead first_within_5 sustained_within_5 sustained_ceiling open_pct edit128_pct edit1152_pct edit3200_pct repair129_1152_pct repair1153_3200_pct final_seed17_pct final_seed42_pct final_seed73_pct'.split())
    for c,r,p in product(cases,['native','chrome','rust'],['9','33']):
        def pair(fn):
            return [stat(c,r,p,e,fn) for e in ('direct','peer')]
        a,b=[[median(v) for v in zip(*(curve(c,r,p,e,s) for s in seeds))] for e in ('direct','peer')]
        assert len(a)==len(b)==3201
        lead=first_last([x<y for x,y in zip(a,b)])
        band=first_last([95*y<=100*x<=105*y for x,y in zip(a,b)])
        ceiling=first_last([100*x<=105*y for x,y in zip(a,b)])[1]
        repair=[pair(lambda t:t[end]-t[start]) for start,end in [(0,128),(128,1152),(1152,3200)]]
        final=pair(lambda t:t[-1])
        assert list(map(median,final))==[a[-1],b[-1]]
        single=pair(lambda t:median(y-x for x,y in zip(t,t[1:])))
        out[f'{c}-{r}-{p}']=dict(a=a,b=b,lead=lead,band=band,ceiling=ceiling,repair=repair,final=final,single=single)
        w.writerow([c,r,p,*lead,*band,ceiling,*[pct(a[i],b[i]) for i in [0,128,1152,3200]],
                    *[pct(median(x),median(y)) for x,y in repair[1:]],*[pct(x,y) for x,y in zip(*final)]])
(here/'curves.js').write_text('window.standing36='+json.dumps(out,separators=(',',':'))+';\n')
