"""Visible DefStatics with and without history. Compare with ordinary-cell audits from the hidden benchmark."""
import gzip,json,sys
from pathlib import Path
from crossover import SHAPES,NAMES,STYLE,plot,model,observed,load
from chunk_cost import fmt

PATH=Path(__file__).with_name('visible.json.gz')

def pack(folder):
    records=[]
    for line in (Path(folder)/'rows.jsonl').read_text().splitlines():
        run=json.loads(line)
        method={'Cold':'Fresh','Ordinary':'Ordinary'}[run['policy'].split('-')[0]]
        samples=[]
        for i,row in enumerate([run['initial']]+run['rows']):
            hidden,visible=row['cells']
            assert hidden['hidden']==1 and visible['hidden']==0 and visible['ds']
            diag=[e['args'][:4] for e in row['events'] if e['name']=='refresh'][-1]
            samples.append(dict(calls=[dict(ms=visible['ms'])],diagnostic=diag,
                sha=row['sha'] if i else run['original'],keys=row.get('keys',[]),
                analyzed=row['phases'][-1]['analyzed'] if i else None))
        records.append([run['shape'],method,run['trial'],samples])
    assert len(records)==32
    PATH.write_bytes(gzip.compress(json.dumps(records,separators=(',',':')).encode(),mtime=0))

def render(draw=True):
    reference=load()
    data=json.loads(gzip.decompress(PATH.read_bytes()))
    NAMES['Ordinary']='DefStatics'
    STYLE['Ordinary']=('#22599a','')
    rows,charts=[],[]
    for shape in SHAPES:
        methods={'Fresh':{},'Ordinary':{}}
        audit=reference[shape,'Fresh'][0]
        for key,name,t,seq in data:
            if key!=shape:continue
            assert t not in methods[name]
            for i,(s,ref) in enumerate(zip(seq,audit,strict=True)):
                assert s['sha']==ref['sha'] and s['keys']==ref.get('keys',[])
                assert s['diagnostic']==ref['diagnostic'],(key,name,t,i)
                if i:
                    assert all(ref['audit']['1'])
                    if name=='Fresh': assert s['analyzed']==401
                    if name=='Ordinary' and key=='near' and i<=3: assert s['analyzed']==1
            methods[name][t]=seq
        assert all(set(v)=={1,2} for v in methods.values())
        fresh,ds=methods.values()
        idx=range(1,len(audit))
        b,a=model(ds,idx)
        fb,fa=model(fresh,idx)
        held=[observed(ds,fresh,t)[1] for t in (1,2)]
        title={'near':'Nearby sum','later':'Second use','one':'Distant sum','two':'Two inputs','shadow':'Shadowing','end':'Final expression','rename99':'Rename at 199','rename199':'Rename at 399'}[shape]
        rows.append([title,f'{fb:.2f}',f'{fa:.2f}',f'{b:.2f}',f'{a:.2f}',fmt(held),str(len(audit)-1)])
        if draw:
            slug='cost-visible-'+shape
            svg=plot(slug,title,{n:model(m,idx) for n,m in methods.items()})
            Path(slug+'.svg').write_text(svg+'\n')
            charts.append((slug,svg))
    return rows,charts

if __name__=='__main__':
    if len(sys.argv)>1:pack(sys.argv[1])
    if PATH.with_name('crossover.json.gz').exists():
        for row in render(False)[0]:print(*row)
