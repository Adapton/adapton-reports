"""Break down the synchronous visible cell. Do not add nested timers to their parents."""
import json,sys,gzip
from collections import Counter
from statistics import median
from pathlib import Path
out=Path(__file__).with_name('phase-cost.json.gz')
def extract(directory):
    root=Path(directory)
    if not __debug__:raise RuntimeError("Validation requires assertions")
    power=[l for l in (root/'browser.log').read_text().splitlines() if l.startswith('POWER ')]
    assert len(power) in (18,24)
    samples=[]
    for r in map(json.loads,(root/'rows.jsonl').read_text().splitlines()):
        m=r['policy'].split('-')[0]
        assert r['shape']=='two' and r['level']==0 and r['initial']['path']==['selected','linear']
        assert len(r['rows'])==7
        for i,x in enumerate([r['initial']]+r['rows']):
            if not r['trial']:
                assert all(a['diag']['ok'] and a['elab']['ok'] and a['hasType'] for a in x['audit'].values())
                if not i:assert x['snapshot']
            cells=[c for c in x['cells'] if not c['hidden']]
            assert cells and all(c['ds'] for c in cells)
            samples.append([m,r['trial'],i,x['sha'] if i else r['original'],[(c['ms'],c['gap']) for c in cells]])
    return [power,samples]
def summarize(data):
    power,samples=data
    assert len(samples)==len(power)*4==len({(m,t,i) for m,t,i,*_ in samples})
    assert all(len({s for m,t,j,s,c in samples if j==i})==1 for i in range(8))
    rows=[]
    for m,t,i,s,cells in samples:
        if not t or not i:continue
        v=Counter()
        for ms,g in cells:
            v['cell']+=ms
            assert sum(k=='djn' for k,*_ in g)==1
            for k,start,d,a in g:
                v[k]+=d
                if k in ('whole','pieces'):v['#'+k]+=1
                if k=='whole':v[str(a)]+=1
                if k=='b0e' or k=='bZ$' and a==1:v['answer']+=d
                if k=='c1i' and a==1:v['chain']+=d
                if k=='b4r':v['encodes']+=1
        v['outside']=v['cell']-v['djn']
        v['other']=v['outside']-v['answer']-v['c9$']
        assert v['other']>=-.3
        rows.append((m,i,v))
    fields='matched cell c9$ answer chain other outside djn request b4r encodes pending stream'.split()
    print('ms except encodes (count)',*fields)
    for m in sorted({r[0] for r in samples}):
        print(m,Counter(a for n,t,i,s,c in samples if n==m and t and i for ms,g in c for k,b,d,a in g if k in ('whole','pieces')))
        for title,idx in [('mixed',range(1,8)),('digits',range(1,4)),('type',range(4,8)),('paste',[4]),('undo/redo',[5,6,7])]:
            z=[v for n,i,v in rows if m==n and i in idx]
            assert len(z)==2*len(idx)
            print(title,*[f'{median(v[k] for v in z):.2f}' for k in fields])
def load():
    return json.loads(gzip.decompress(out.read_bytes()))
SOURCES = (
    'e1a4358d2240e7f37ea4f007c4fbb66d15ceee6bf715c999a487fbc814ab0cd4',
    '8f244a4da7ec80bbeb88bee228c59d469030e87d3c85d0d01334a1bc2f508017',
    '138d321584d0d117e7768af480ded1650795ff318cb221e8dae6c9550abe7a49',
    'f8e2eaaad6733d26d3ce7af40f9dc740d9dd119150ba8e97b55835cec99d0c12',
    '13572da61edd181eb1ff024b4821ecf3ecb18a3e6364599b68c348d14bbd5a51',
    'f8e2eaaad6733d26d3ce7af40f9dc740d9dd119150ba8e97b55835cec99d0c12',
    '13572da61edd181eb1ff024b4821ecf3ecb18a3e6364599b68c348d14bbd5a51',
    'f8e2eaaad6733d26d3ce7af40f9dc740d9dd119150ba8e97b55835cec99d0c12',
)

def verify(pair):
    """Report 037 two-input protocol v1. Check meaning, not which engine won."""
    if not __debug__:
        raise RuntimeError('Run validation without python -O')
    assert len(pair)==2
    for forced,(power,samples) in enumerate(pair):
        methods=['Cold','Ordinary','Prefix','Standing'] if forced else ['Standing','Ordinary','Prefix']
        plan=[(m,t,i) for t in (1,2,0) for m in (methods[::-1] if t==2 else methods) for i in range(8)]
        assert [(m,t,i) for m,t,i,*_ in samples]==plan,'missing, reordered or duplicate session'
        assert len(power)==6*len(methods)
        for m,t,i,sha,cells in samples:
            assert sha==SOURCES[i] and cells,(m,t,i,'unexpected program or edit')
            if not t:continue  # reference checking adds calls to validation runs
            for ms,g in cells:
                where=(m,t,i)
                def interval(name,lane=None):
                    hits=[(x,x+d) for k,x,d,a in g if k==name and (lane is None or lane==a)]
                    assert len(hits)==1 and hits[0][0]<=hits[0][1],(where,name,hits)
                    return hits[0]
                _,prepared=interval('c9$')
                start,end=interval('b0e',0) if m in ('Cold','Ordinary') else interval('bZ$',1)
                result,_=interval('djn')
                if forced:
                    left,right=interval('matched')
                    assert prepared<=left<=start<=end<=right<=result,(where,'answer timer crosses phases')
                    assert 0<right-left<=ms,(where,'invalid answer duration')
                else:
                    assert not any(k=='matched' for k,*_ in g)
                    assert prepared<=start<=end<=result,where
                paths=[k for k,*_ in g if k in ('whole','pieces')]
                expected='whole' if forced or m!='Ordinary' else 'pieces'
                assert paths==([expected] if i<=4 else []),(where,'request path changed',paths)
                assert all(a=='no analysis of these statics' for k,_,_,a in g if k=='whole'),where

def lines(data,key,indices):
    methods={}
    for m in ['Cold','Ordinary','Prefix','Standing']:
        def value(cells):
            return sum(ms if key=='cell' else sum(d for k,_,d,_ in g if k==key) for ms,g in cells)
        z={(t,i):value(c) for n,t,i,s,c in data[1] if t and n==m}
        assert len(z)==16
        methods[{'Cold':'Fresh','Ordinary':'Ordinary'}.get(m,m+'Shared')]=(median(z[t,0] for t in (1,2)),median(z[t,i] for t in (1,2) for i in indices))
    return methods
def charts():
    from crossover import plot,panels
    pair=load()
    verify(pair)
    return [(slug,plot(slug,title,lines(pair[1],measure,idx),horizon=16 if measure=='matched' else 10)) for measure in ['matched','cell'] for key,title,idx in panels('two') for slug in ['cost-control'+measure+'-'+key]]
if __name__=='__main__':
    pair=[extract(p) for p in sys.argv[1:]] if len(sys.argv)>1 else load()
    verify(pair)
    for x in pair:summarize(x)
    if len(sys.argv)>1:out.write_bytes(gzip.compress(json.dumps(pair).encode(),mtime=0))
