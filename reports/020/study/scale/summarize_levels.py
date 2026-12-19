import csv,statistics as st
from pathlib import Path
med=st.median
seeds=range(12345,12348)
def grid(c,p):
    curves={a:[] for a in ('AF','AC','AD')}
    work={a:[] for a in curves}
    pages=[]
    for s in seeds:
        meta=[int(r[4]) for r in csv.reader(open(f'levels/{s}.meta')) if r[2:4]==[str(c),str(p)]]
        assert len(meta)==1
        pages+=meta
        data=list(csv.reader(open(f'levels/{s}-{c}-{p}.csv')))
        assert len(data)==594
        for e in range(65):
            assert len({tuple(r[10:]) for r in data if int(r[5])==e})==1
        for a in curves:
            group=[r for r in data if r[3]==a]
            runs=[[float(r[6]) for r in group if int(r[4])==t] for t in range(1,4)]
            assert all(len(run)==65 for run in runs)
            curves[a].append(list(map(med,zip(*runs))))
            warm=[r for r in group if r[4]=='0']
            work[a].append([int(warm[0][8]),int(warm[1][7]),int(warm[2][7])])
    ref=list(map(med,zip(*curves['AF'])))
    for a in ['AC','AD']:
        y=list(map(med,zip(*curves[a])))
        wins=[i for i in range(65) if y[i]<ref[i]]
        steady=next((i for i in wins if all(j in wins for j in range(i,65))),None)
        yield [a,c,p,med(pages),*map(med,zip(*work[a])),ref[0],y[0],round(y[0]/ref[0],3),min(wins,default=None),steady,ref[-1],y[-1],round(ref[-1]/y[-1],3)]
with open('levels.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('variant,settle_level,page_level,pages,initial_spans,pops_edit1,pops_edit2,fresh_us0,initial_us,overhead,first,sustained,fresh_us64,total_us64,speedup'.split(','))
    for c in range(3,12):
        for p in range(3,8):out.writerows(grid(c,p))
