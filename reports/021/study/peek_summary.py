import csv
from statistics import median as med
from pathlib import Path

def rows(name):
    with Path(name).open() as f:
        for row in csv.reader(f):
            yield tuple(row[:3]), list(map(int,row[3:]))

old=dict(rows('tour-count.csv'))
counts=dict(rows('peek-count.csv'))
times={(k,r[0]):r for k,r in rows('peek-timed.csv')}
curves={(k,r[0]):r[1:] for k,r in rows('peek-timed.log')}
assert len(counts)==45 and len(times)==len(curves)==450
print('case method build_ms edits_ms total_ms seed_min_ms seed_max_ms edges gets signals checks reevaluations buildExact buildLost peeks comparisons exact')
for w in ['arc','small','jump']:
    for m in ['scan','leaf','t5','leaf5','segment']:
        result=[]
        for seed in ['12345','12346','12347']:
            k=w,seed,m
            c=counts[k]
            if m in ['scan','t5']:
                o=old[w,seed,'5' if m=='t5' else '-1']
                assert c[3:13]==o[3:13] and c[15:18]==[o[16],o[19],o[21]] and c[20:22]==o[13:15],k
            else:
                assert c[14]==sum(c[15:17]) and c[19]==sum(c[20:22])
            assert c[16]-c[17]==c[18],k
            if m=='segment':
                assert c[16]==c[18] and c[17]==0
            samples=[]
            for rep in range(1,11):
                t=times[k,rep]
                a=curves[k,rep]
                assert len(a)==128 and a==sorted(a) and abs(a[-1]-sum(t[1:3]))<=1
                samples.append([t[1],t[2],a[-1]])
            result.append([med(col)/1000 for col in zip(*samples)]+[c[i] for i in (4,5,7,8,9,16,17,19,20,21)])
        vals=list(map(med,zip(*result)))
        totals=[r[2] for r in result]
        print(w,m,*[f'{x:.3f}' for x in vals[:3]+[min(totals),max(totals)]],*vals[3:])
