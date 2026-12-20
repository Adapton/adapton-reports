import csv, json
from statistics import median
from pathlib import Path

def read(name):
    with open(name+'.csv') as f:
        for n,seed,shape,mode,edits,*row in csv.reader(f):
            assert n=='10000' and edits=='128'
            yield (int(seed),shape,mode),list(map(int,row))
runs=[dict(read('remove-time'+s)) for s in ['','2','3']]
counts=dict(read('remove-count'))
verified=dict(read('remove-verify'))
def summary(shape):
    data=[]
    for seed in range(12345,12348):
        assert (seed,shape,'verify') in verified
        c=counts[seed,shape,'count']
        assert c[3]==c[9]+2
        r={}
        for method in ['fresh','time']:
            times=[t[seed,shape,method][:3] for t in runs]
            r[method]=list(map(median,zip(*[x+[sum(x)] for x in times])))
        data.append(r['fresh']+r['time']+c[3:])
    return list(map(median,zip(*data)))
clouds={w:summary(w) for w in ['gaussian','disk','circle']}
for w,x in clouds.items():print(w,x)
def heights(name):
    return {(int(n),w,int(k)):list(map(int,row)) for n,w,k,m,*row in csv.reader(open('height-'+name+'.csv'))}
t=heights('time')
c=heights('count')
v=heights('verify')
assert len(c)==len(t)==32 and len(v)==24
for (n,w,k),a in c.items():
    b=c[n,w,-1]
    assert a[2]-a[0]==b[2]-n and a[3]==b[3] and a[7:-1]==b[7:-1]
    if k!=-1:assert (n,w,k) in v
pages={str(n)+w:[t[n,w,k][4:7]+c[n,w,k][:4]+c[n,w,k][7:] for k in [-1,3,5,7]] for n,w,k in c if k==-1}
Path('cloud-summary.json').write_text(json.dumps(dict(clouds=clouds,pages=pages),separators=(',',':')))
