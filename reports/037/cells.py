"""Check the cell swap and summarize the three early forward actions."""
import json,sys
from pathlib import Path
from statistics import mean
def summarize(folder):
    sessions=list(map(json.loads,(Path(folder)/'rows.jsonl').read_text().splitlines()))
    assert len(sessions)==5
    sig=None
    out={}
    n=int(sessions[0]['name'][5:])
    for s in sessions:
        mode=s['policy']
        ds=mode.startswith('DefStatics')
        hidden=ds or 'HiddenDS' in mode
        user=ds or 'UserDS' in mode
        name=('D' if user else 'S')+('D' if hidden else 'S')
        if ds and 'Stable' not in mode:name='original'
        rows=s['rows']
        assert len(rows)==(12 if n==400 else 10)
        trace=(s['original'],[(r['sha'],r['kind'],r['keys'],r['diag']) for r in rows])
        assert sig is None or sig==trace
        sig=trace
        for r in rows:
            assert len(r['parseChecks'])==r['identity'].get('partial',0)
            assert all(c['syntax'] and c['snapshot'] for c in r['parseChecks'])
            assert len(r['cells'])==2*r['refreshes']
            assert [c['hidden'] for c in r['cells']]==[1,0]*r['refreshes']
            assert [c['ds'] for c in r['cells']]==[hidden,user]*r['refreshes']
            assert set(r['audit'])=={k for k,d in [('1',user),('2',hidden)] if not d}
            for k,c in r['audit'].items():
                assert c['diag']['ok'] and c['elab']['ok'] and c['root']==16
                assert c['n']==c['expected']==sum(r['diag'][2:] if k=='1' else r['diag'][:2])
        g=[r for r in rows if r['kind']=='first']
        assert len(g)==3
        def avg(f):return round(mean(f(r) for r in g),2)
        def cell(h):return avg(lambda r:sum(c['ms'] for c in r['cells'] if c['hidden']==h))
        out[name]=dict(user=cell(0),hidden=cell(1),statics=avg(lambda r:sum(r['checks'])),
                       frame=avg(lambda r:r['settled']),samples=[r['cells'] for r in g],
                       analyzed=[[p['analyzed'] for p in r['phases']] for r in g],
                       refreshes=[r['refreshes'] for r in rows])
    assert set(out)=={'original','DD','DS','SD','SS'}
    return n,out
if __name__=='__main__':
    print(json.dumps(dict(sorted(summarize(d) for d in sys.argv[1:])),indent=2))
