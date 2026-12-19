import csv,collections,json,statistics,pathlib,sys
from statistics import median
from pathlib import Path
data={}
for path in sorted(Path('runs').glob('*.csv')):
    tracks=collections.defaultdict(lambda:[[] for _ in range(4)])
    counts=collections.defaultdict(list)
    for row in csv.reader(open(path)):
        seed,k,zone,alg,rep,e,us,pops,spans,paths,dist,move=row
        if alg not in ('AF','BF','AC','BC'):continue
        t=tracks[alg][int(rep)]
        assert int(e)==len(t)
        t.append(round(float(us)))
        if rep=='0':counts[alg].append(list(map(int,[pops,spans,paths,dist,move])))
    for alg,tt in tracks.items():
        assert [len(t) for t in tt]==[65 if zone=='walk' else 3]+[513 if zone=='remote' else 65]*3
        assert all(t==sorted(t) for t in tt)
    data.setdefault(zone+'-'+k,{})[seed]={a:[list(map(median,zip(*ts[1:]))),counts[a]] for a,ts in tracks.items()}
def crossings(a,b):
    first=next((i for i,(x,y) in enumerate(zip(a,b)) if x<y),None)
    last=max((i for i,(x,y) in enumerate(zip(a,b)) if x>=y),default=-1)+1
    return first,None if last==len(a) else last
with open('crossovers.csv','w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow('location scale layout method first sustained initial_us final_us fresh_final_us'.split())
    for key,layouts in sorted(data.items(),key=lambda x:(x[0].split('-')[0],int(x[0].split('-')[1]))):
        if len(layouts)<3:continue
        print(key,end=' ')
        for name in [*layouts,'median']:
            def col(alg):
                return layouts[name][alg][0] if name!='median' else list(map(median,zip(*(v[alg][0] for v in layouts.values()))))
            for alg in ['BC','AC']:
                a=col(alg);b=col(alg[0]+'F')
                f,l=crossings(a,b)
                w.writerow([*key.split('-'),name,alg,f,l,a[0],a[-1],b[-1]])
                if name=='median':print(alg,f,l,round(b[-1]/a[-1],2),end=' | ')
        print()
Path('tracks.json').write_text(json.dumps(data,separators=(',',':')))
