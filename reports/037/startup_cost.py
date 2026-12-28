"""Startup probes on the same visible two-input answer. No hidden or result timers."""
import gzip,json,sys
from pathlib import Path
from statistics import median
from phase_cost import SOURCES
OUT=Path(__file__).with_name('startup-cost.json.gz')
names=['K3','Profile','Deep','Edge','Name','Reuse']
def extract(root,label):
    root=Path(root)
    power=[l for l in (root/'browser.log').read_text().splitlines() if l.startswith('POWER ')]
    methods=['Prefix','PrefixTagged','Standing','StandingTagged'] if label=='Reuse' else ['Prefix','Standing']
    if label=='Batch':methods=['Prefix','PrefixTags','PrefixBatch','StandingBatch','StandingTags','Standing']
    if label=='Short':methods=['PrefixTags','PrefixShort','StandingShort','StandingTags']
    assert len(power)==6*len(methods)
    rows=[]
    for r in map(json.loads,(root/'rows.jsonl').read_text().splitlines()):
        m,t=r['policy'].split('-')[0],r['trial']
        assert r['shape']=='two' and r['level']==(3 if label in ('K3','Edge') else 0)
        assert r['initial']['path']==['selected','linear']
        cells=[]
        for i,x in enumerate([r['initial']]+r['rows']):
            assert SOURCES[i]==(x['sha'] if i else r['original'])
            if not t:
                assert i or x['snapshot']
                assert all(a['diag']['ok'] and a['elab']['ok'] and a['hasType'] for a in x['audit'].values())
            visible=[c for c in x['cells'] if not c['hidden']]
            assert visible and all(c['ds'] for c in visible)
            total=0
            for c in visible:
                if label in ('Batch','Short'):
                    expected=[400,400,400 if m.startswith('Prefix') else 0] if not i else None
                    assert c['family']==expected,(m,t,i,c['family'])
                g=c['gap']
                def one(name,lane=None):
                    hits=[(x,d) for k,x,d,a in g if k==name and (lane is None or lane==a)]
                    assert len(hits)==1,(name,len(hits))
                    return hits[0]
                b,d=one('matched')
                a,h=one('c9$')
                start,width=one('bZ$',1)
                assert a+h<=b<=start<=start+width<=b+d<=one('djn')[0]
                total+=d
                if t:
                    assert [k for k,*_ in g if k in ('whole','pieces')]==(['whole'] if i<=4 else [])
            if i==0:
                details={k:d for k,x,d,lane in g if k in ('inputs','setup','walk','body','bind','index','symbols')}
            if not i and label=='Name':details['calls']=next(a for k,x,d,a in g if k=='symbols')
            cells.append(total)
        assert len(cells)==8
        rows.append([m,t,cells,details])
    assert [(m,t) for m,t,*_ in rows]==[(m,t) for t in (1,2,0) for m in (methods[::-1] if t==2 else methods)]
    return dict(label=label,power=power,rows=rows)
def summarize(groups):
    for group in groups:
        for m in sorted({r[0] for r in group['rows']}):
            z=[(v,p) for n,t,v,p in group['rows'] if n==m and t]
            assert len(z)==2
            print(group['label'],m,'B A totals',*[f'{x:.2f}' for x in [median(v[0] for v,p in z),median(x for v,p in z for x in v[1:]),*[sum(v) for v,p in z]]])
            if group['label']=='Name':print([(p['calls'],round(p['symbols'],2)) for v,p in z])
            if group['label']=='Deep':
                for v,p in z:
                    print('initial',round(v[0],2),{k:round(x,2) for k,x in p.items()},'walk outside steps',round(p['walk']-p['body'],2),'outside loop',round(v[0]-p['inputs']-p['setup']-p['walk'],2))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    if len(sys.argv)>1:
        assert len(sys.argv)==1+len(names)
        groups=[extract(f,n) for f,n in zip(sys.argv[1:],names)]
        OUT.write_bytes(gzip.compress(json.dumps(groups).encode(),mtime=0))
    else:groups=json.loads(gzip.decompress(OUT.read_bytes()))
    summarize(groups)

def charts():
    from phase_cost import load,lines,verify
    from crossover import NAMES,STYLE,panels,plot
    pair=load()
    verify(pair)
    groups={g['label']:g['rows'] for g in json.loads(gzip.decompress(OUT.read_bytes()))}
    assert set(groups)==set(names)
    results=[]
    for m in ['Prefix','Standing']:
        for suffix,label,color,dash in [('K3','K3','#965628','4 4'),('Edge','edges','#6f458a','10 3'),('Tagged','tags','#3c7231','3 3'),]:
            NAMES[m+suffix]=m+' '+label
            STYLE[m+suffix]=(color,dash)
    for slug,group in [('initprefix','Prefix'),('initstanding','Standing'),('inittags','Reuse')]:
        for key,title,idx in panels('two'):
            data=lines(pair[1],'matched',idx)
            chart={n:data[n] for n in ('Fresh','Ordinary')}
            def estimate(label,m):
                samples=[v for n,t,v,p in groups[label] if n==m and t]
                assert len(samples)==2
                return median(v[0] for v in samples),median(v[i] for v in samples for i in idx)
            if group=='Reuse':
                for m in ['Prefix','Standing']:
                    chart[m+'Shared']=estimate('Reuse',m)
                    chart[m+'Tagged']=estimate('Reuse',m+'Tagged')
                STYLE['StandingTagged']=('#94366a','10 3')
            else:
                chart[group+'Shared']=data[group+'Shared']
                for label in ['K3','Edge']:chart[group+label]=estimate(label,group)
            name='cost-'+slug+'-'+key
            results.append((name,plot(name,title,chart)))
    return results
