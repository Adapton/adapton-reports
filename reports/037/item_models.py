"""Validate the captured checker contract and return separate startup and repair samples."""
from pathlib import Path
from statistics import median
from itertools import permutations
import gzip,json,math,re
if not __debug__: raise RuntimeError('assertions required')
engines=['Fresh','Ordinary','Adapton']
names={'Fresh':'Fresh','Ordinary':'DefStatics','Adapton':'Adapton'}
titles={'digit':'Digit','type':'Type change','fan':'50 readers','bodies':'Nested bodies','end':'Final expression','rename':'Shadowing','missing':'Missing name'}
def load(path=Path(__file__).with_name('shared-items.json.gz')):
    data=json.loads(gzip.decompress(Path(path).read_bytes()))
    mutant=data.pop('mutation')
    assert [t['mutation'] for t in mutant['replay']]==[None]*3+engines[1:]
    for t in mutant['replay']:
        assert [i for i,a in enumerate(t['actions']) if not a['check']['diag']['ok']]==([2,4] if t['mutation'] else [])
    cases={}
    for key,r in data.items():
        n=int(key.split('-')[0])
        assert r['name']=='chain'+str(n) and key==str(n)+'-'+r['shape']
        assert all("['1', 'balanced'] 140.0.7339.16" in s for s in r['environment'])
        assert re.fullmatch('[0-9a-f]{64}',r['source'])
        kind=r['shape']
        if kind.startswith('rename'): kind='missing' if kind=='renameMissing' else 'rename'
        edits=r['edits']
        expected=['inner','outer','inner','rename','inner','rename'] if kind in ('rename','missing') else ['end']*5 if kind=='end' else ['preserve','float','int','float','int']
        assert [e['kind'] for e in edits]==expected
        hashes=[r['source']]+[e['sha'] for e in edits]
        assert all(a!=b for a,b in zip(hashes,hashes[1:]))
        assert hashes[1]==hashes[3]
        if len(hashes)==7:assert hashes[2]==hashes[0] and hashes[1]==hashes[5] and hashes[4]==hashes[6]
        else:assert hashes[2]==hashes[4]
        runs=r['replay']
        assert [a['method'] for a in runs[:3]]==engines and len(runs)==21
        assert set(tuple(t['method'] for t in runs[i:i+3]) for i in range(3,21,3))==set(permutations(engines))
        total=(round(n*74/550) if kind=='bodies' else n)+1
        for j,t in enumerate(runs):
            assert t['audit']==(j<3) and len(t['actions'])==len(hashes)
            control=runs[engines.index(t['method'])]['actions']
            for i,a in enumerate(t['actions']):
                assert math.isfinite(a['ms']) and a['ms']>0
                assert (a['bodies'],a['summed'])==(control[i]['bodies'],control[i]['summed'])
                if t['method']=='Fresh' or i==0:assert a['bodies']==a['summed']==total
                if t['method']=='Adapton':
                    w=a['work']
                    assert w['scanned']==w['materialized']==total and w['bodies']==a['bodies']
                    assert w['submitted']==int(i>0)
                if j>=3:continue
                c=a['contexts']
                assert a['check']['diag']['ok'] and a['check']['elab']['ok']
                assert c['input']==c['missing']==0 and c['count']==total
                if j==0 or i==0:assert c['stale']==0
                assert len(c['sites'])==a['bodies'] and len(c['sums'])==a['summed']
                if j==2:
                    other=runs[1]['actions'][i]['contexts']
                    assert c['sites']==other['sites'] and c['sums']==other['sums']
                    assert (c['stale'],c['expressions'])==(other['stale'],other['expressions'])
        groups={'digit':[1],'type':[2,3,4,5]} if kind=='two' else {kind:list(range(2 if kind in ('fan','bodies') else 1,len(hashes)))}
        for title,indices in groups.items():
            results={}
            for j,m in enumerate(engines):
                series=[t['actions'] for t in runs[3:] if t['method']==m]
                starts=[s[0]['ms'] for s in series]
                repairs=[s[i]['ms'] for s in series for i in indices]
                results[m]=dict(B=median(starts),A=median(repairs),maximum=max(repairs),observed=[sum(x['ms'] for x in s) for s in series],audit=runs[j]['actions'][indices[0]])
            cases[(n,title)]=results
    return cases
if __name__=='__main__':
    for k,rows in load().items():
        print(k,' '.join(f"{m} {v['B']:.2f} + {v['A']:.2f}x" for m,v in rows.items()))
