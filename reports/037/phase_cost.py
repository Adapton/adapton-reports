"""Break down the synchronous visible cell. Do not add nested timers to their parents."""
import json,sys,gzip
from collections import Counter
from statistics import median
from pathlib import Path
out=Path(__file__).with_name('phase-cost.json.gz')
def extract(directory):
    root=Path(directory)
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
def verify(pair):
    baseline={}
    for forced,(power,samples) in enumerate(pair):
        assert len(power)==(24 if forced else 18)
        for m,t,i,sha,cells in samples:
            assert baseline.setdefault(i,sha)==sha
            if not t:continue
            for ms,g in cells:
                assert sum(k=='matched' for k,*_ in g)==forced
                paths=[k for k,*_ in g if k in ('whole','pieces')]
                if i:
                    expected='whole' if forced or m!='Ordinary' else 'pieces'
                    assert paths==([expected] if i<=4 else []),(m,t,i,paths)
                if forced:assert all(k!='pieces' for k,*_ in g)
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
