"""Matched answer probe for loop helper names. Each replay has its own controls."""
import gzip,json,sys
from pathlib import Path
from statistics import median
from startup_cost import extract
OUT=Path(__file__).with_name('family-cost.json.gz')
def load():
    return json.loads(gzip.decompress(OUT.read_bytes()))
def model(group,m,idx):
    runs=[v for n,t,v,p in group['rows'] if n==m and t]
    assert len(runs)==2 and all(len(r)==8 for r in runs)
    return median(v[0] for v in runs),median(v[i] for v in runs for i in idx)
def report(groups):
    for g in groups:
        print(g['label'],'initial1 initial2 B A digits type total1 total2')
        for m in sorted({r[0] for r in g['rows']}):
            z=[v for n,t,v,p in g['rows'] if m==n and t]
            vals=[v[0] for v in z]+list(model(g,m,range(1,8)))+[model(g,m,idx)[1] for idx in [range(1,4),range(4,8)]]+[sum(v) for v in z]
            print(m,*[f'{x:.2f}' for x in vals])
def charts():
    from phase_cost import load as reference,lines,verify
    from crossover import NAMES,STYLE,panels,plot
    pair=reference()
    verify(pair)
    batch,short=load()
    results=[]
    for sched in ['Prefix','Standing']:
        for suffix,color,dash in [('Tags','#93510c','8 3'),('Batch','#72366c','3 3'),('Short','#096b64','3 3')]:
            NAMES[sched+suffix]=sched+' '+suffix.lower()
            STYLE[sched+suffix]=(color,dash)
        for g,arms in [(batch,['','Tags','Batch']),(short,['Tags','Short'])]:
            for key,title,idx in panels('two'):
                ref=lines(pair[1],'matched',idx)
                series={k:ref[k] for k in ['Fresh','Ordinary']}
                for arm in arms:
                    series[sched+arm]=model(g,sched+arm,idx)
                slug='cost-'+g['label'].lower()+sched.lower()+'-'+key
                results.append((slug,plot(slug,title,series)))
    return results
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    if len(sys.argv)>1:
        assert len(sys.argv)==3
        data=[extract(sys.argv[1],'Batch'),extract(sys.argv[2],'Short')]
        OUT.write_bytes(gzip.compress(json.dumps(data).encode(),mtime=0))
    else:data=load()
    report(data)
