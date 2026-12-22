"""Import the port's checked traces and compute paired QuickHull summaries."""
from pathlib import Path
from statistics import median
import json, sys, itertools

root = Path(__file__).resolve().parent
clients = ('fresh','isolate','ordinary','fresh-read','isolate-read','ordered','twice')
seeds = (12345,12346,12347)
cases = list(itertools.product([10000,50000],['gaussian','disk'],['pivot','target']))

def validate(batch):
    assert sorted(batch['checks']) == list(map(str,seeds))
    for changed,stale in batch['checks'].values():
        assert 0 <= changed <= 32 and stale == changed+1
        if batch['schedule']=='target':
            assert changed>=16
    assert set(batch['times'])=={f'{s}/{i}/{c}' for s,i,c in itertools.product(seeds,range(7),clients)}
    for r in batch['times'].values():
        assert len(r)==33 and r==sorted(r) and all(type(x)==int and x>0 for x in r)

def path(n,dist,schedule):
    return root/f'quickhull-{n}-{dist}-{schedule}.json'

def collect(lines):
    batches={k:dict(checks={},times={},schedule=k[2]) for k in cases}
    for line in lines:
        for marker in ['QCHECK','QTIME']:
            if marker+' [' not in line: continue
            n,dist,d,seed,*data=json.loads(line.split(marker+' ',1)[1])
            batch=batches[n,dist,d]
            if marker=='QCHECK':
                key,store,v=str(seed),batch['checks'],data
            else:
                i,c,v=data
                key,store=f'{seed}/{i}/{c}',batch['times']
            assert key not in store
            store[key]=v
    for k,batch in batches.items():
        validate(batch)
        path(*k).write_text(json.dumps(batch,separators=(',',':'))+'\n')

def summary(n,dist,schedule):
    f=path(n,dist,schedule)
    data=json.loads(f.read_text())
    validate(data)
    times=data['times']
    curves={}
    for c in clients:
        by_seed=[list(map(median,zip(*(times[f'{s}/{i}/{c}'] for i in range(7))))) for s in seeds]
        curves[c]=[v/1e6 for v in map(median,zip(*by_seed))]
    return dict(n=n,dist=dist,schedule=schedule,curves=curves,
                changed=sum(v[0] for v in data['checks'].values()),
                stale=sum(v[1] for v in data['checks'].values()),source=f.name)

def render():
    rows=[summary(*k) for k in cases]
    old=json.loads((root.parents[1]/'022/polish/hull.json').read_text())
    table=[]
    for i,row in enumerate(rows):
        n,dist,schedule=cases[i]
        a=row['curves']
        label=f'{n//1000}K · {dist} · {schedule}'
        prior='—'
        if schedule=='pivot':
            ref,=[r for r in old if (r['n'],r['dist'],r['edit'],r['client'],r['k'])==(n,dist,'pivot','isolate',7)]
            prior=f"{ref['speed']:.2f}×"
        ratios=[a[c][-1]/a[base][-1] for c,base in [('fresh','isolate'),('ordinary','isolate'),
                ('fresh-read','isolate-read'),('ordered','isolate-read'),('twice','isolate-read')]]
        table.append(f'<tr><td><button data-hull="{i}">{label}</button></td><td>{prior}</td>'+
            ''.join(f'<td>{v:.2f}×</td>' for v in ratios)+
            f"""<td>{row['stale']} / 99</td><td><a href="polished/{row['source']}">runs</a></td></tr>""")
    return ''.join(table),json.dumps(rows,separators=(',',':'))

if __name__=='__main__':
    if len(sys.argv)>1: collect(Path(sys.argv[1]).read_text().splitlines())
    for k in cases:
        row=summary(*k)
        print(*k,row['stale'],[round(x[-1],3) for x in row['curves'].values()])
