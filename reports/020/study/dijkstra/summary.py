import csv
from statistics import median
def read(file):
    with open(file+'.csv') as f:
        for n,s,unit,*xs in csv.reader(f):
            yield (int(n),int(s),unit=='true'),xs

raw=list(read('raw'))
mod=list(read('mod'))
witness=dict(read('witness'))
def aggregate(n,unit):
    rows=[]
    for s in [12345,12346,12347]:
        k=(n,s,unit)
        vals=[r for key,r in raw if k==key]
        assert len(vals)==9
        chk,=[r for r in vals if r[0]=='check']
        edges=int(chk[2])
        a,b,c,d=map(int,witness[k])
        assert [a,b+c,d]==list(map(int,chk[5:8]))
        assert a+b+c+d==edges
        changes,visits,revisions,gets,sig,reruns=map(int,chk[8:])
        assert visits==gets==4*edges+2*changes and sig==reruns==4*edges
        metrics=[edges,a,b,c,d,changes,visits,revisions,gets,sig,reruns]
        for m in ['fresh','trace']:
            v=[r for r in vals if r[0]==m]
            assert sorted(int(r[1]) for r in v)==[1,2,3,4]
            metrics.extend(median(float(r[i]) for r in v) for i in [3,4])
        if not unit:
            v=[r for key,r in mod if k==key]
            assert len(v)==2
            assert v[0][0]=='true' and v[1][0]=='false'
            metrics.extend(map(float,v[1][2:4]))
            metrics.extend(map(int,v[0][4:]))
        rows.append(metrics)
    return list(map(median,zip(*rows)))
for unit in [False,True]:
    for n in [100,400,1000]:
        r=aggregate(n,unit)
        if r: print(n,unit,*r)
