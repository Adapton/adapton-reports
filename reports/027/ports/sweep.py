import json,statistics,subprocess,sys
from pathlib import Path
def median(runs):return list(map(statistics.median,zip(*runs,strict=True)))
def cross(a,b):return next((i for i in range(len(a))if all(x<y for x,y in zip(a[i:],b[i:]))),None)
def run(seed,client,mode):
    return subprocess.check_output(['./counts' if mode=='count' else './timing',test,str(n),str(k),str(seed),client,mode],text=True)
for test in sys.argv[1:]:
    rows=[]
    seeds=[12345,12346,12347]
    for n in [10000,50000]:
        for k in [7,8,9,10]:
            times={'inc':[],'fresh':[]}
            for seed in seeds:
                series={'inc':[],'fresh':[]}
                for i in range(3):
                    for client in (['inc','fresh'] if (seed+i)%2 else ['fresh','inc']):
                        curve=json.loads(run(seed,client,'time'))
                        assert len(curve)==129 and sorted(curve)==curve
                        series[client].append(curve)
                for client in times:times[client].append(median(series[client]))
            a,b=median(times['inc']),median(times['fresh'])
            rows.append(dict(n=n,k=k,a=a,b=b,cross=cross(a,b),seeds=list(map(cross,times['inc'],times['fresh']))))
            print(test,n,k,round(a[0]/b[0],2),rows[-1]['cross'],round(b[-1]/a[-1],2),flush=True)
    for row in rows:
        n,k=row['n'],row['k']
        counts=[list(map(int,line.split()))for seed in seeds for line in run(seed,'inc','count').splitlines()[1:]]
        assert len(counts)==384
        row['peaks']=list(map(max,zip(*counts)))
    for row in rows:
        n,k=row['n'],row['k']
        for seed in seeds:
            for c in ['inc','fresh']:run(seed,c,'check')
    Path(test+'.json').write_text(json.dumps(rows,separators=(',',':')))
