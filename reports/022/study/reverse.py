from statistics import median
from pathlib import Path
import csv
rows=list(csv.reader(Path(__file__).with_suffix('.csv').open()))
rows+=list(csv.reader(Path(__file__).with_name("reverse-neighbors.csv").open()))
assert len(rows)==180 and all(len(r)==136 for r in rows)
def stats(p,a):
    ahead=[i for i in range(129) if p[i]>a[i]]
    lost=[i for i in range(129) if p[i]<=a[i]]
    return (round(a[0]/p[0],2),min(ahead,default=None),None if 128 in lost else 1+max(lost,default=-1),*[round(p[j]/a[j],2) for j in (8,32,128)])
def med(data):return list(map(median,zip(*data)))
table=[]
for n in (10000,50000):
 for k in (5,7,8,9,10):
    both=[]
    subset=[r for r in rows if r[:2]==[str(n),str(k)]]
    for seed in (12345,12346,12347):
        both.append([med([list(map(int,r[7:])) for r in subset if int(r[2])==seed and r[4]==m]) for m in ('false','true')])
    print(n,k,'mean length',round(n/median(int(r[5])for r in subset),1),'max',max(int(r[6]) for r in subset),stats(*map(med,zip(*both))),'sustained per seed',[stats(*b)[2] for b in both])
    a,first,cross,*speed=stats(*map(med,zip(*both)))
    assert first==cross
    table.append([f'{n//1000}K',k,round(n/median(int(r[5]) for r in subset),1),max(int(r[6]) for r in subset),f'{a:.2f}×',cross or '—',' / '.join(str(stats(*b)[2] or '—') for b in both),*[f'{x:.2f}×' for x in speed]])
if __name__=='__main__':
 import json
 Path(__file__).with_suffix('.json').write_text(json.dumps(table,ensure_ascii=False)+'\n')
