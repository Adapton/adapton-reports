"""Summarize the DefStatics attribution experiment, one artifact directory per size."""
import json,sys
from pathlib import Path
from statistics import mean

def check(folder):
    records=list(map(json.loads,(Path(folder)/'rows.jsonl').read_text().splitlines()))
    labels={'DefStatics-IdentityPartial':'DS','DefStatics-IdentityPartialSkip':'DS reuse',
            'Standing-ReuseSlotsCutTailIdentityPartial':'Standing'}
    assert len(records)==3 and set(labels)=={s['policy'] for s in records}
    n=int(records[0]['name'][5:])
    answer={}
    prev=None
    for s in records:
        mode=labels[s['policy']]
        rows=s['rows']
        assert len(rows)==(12 if n==400 else 10)
        sig=(s['original'],[(r['sha'],r['kind'],r['keys'],r['diag']) for r in rows])
        assert prev in (None,sig)
        prev=sig
        for r in rows:
            assert int(mode!='Standing') in r['paths']
            assert len(r['parseChecks'])==r['identity'].get('partial',0)
            assert all(c['syntax'] and c['snapshot'] for c in r['parseChecks'])
            if mode=='Standing':
                assert set(r['audit'])=={'1','2'}
                for lane,c in r['audit'].items():
                    assert c['n']==c['expected']==sum(r['diag'][2:] if lane=='1' else r['diag'][:2])
                    assert c['elab']['ok'] and c['diag']['ok'] and c['root']==16
        group=[r for r in rows if r['kind']=='first']
        assert len(group)==3
        def avg(f):return round(mean(f(r) for r in group),2)
        summary={'statics':avg(lambda r:sum(r['checks'])),'frame':avg(lambda r:r['settled']),
                 'samples':[r['phases'] for r in group],'refreshes':[r['refreshes'] for r in rows]}
        if mode!='Standing':
            for r in group:
                assert r['phases']
                assert sum(p['skipped'] for p in r['phases'])==int(mode=='DS reuse')
            for k in ['source','semantic','stitch','result','prepare','chain','assemble','analyzed','summed','visited']:
                summary[k]=avg(lambda r:sum(p[k] for p in r['phases']))
        else:
            summary['evaluated']=avg(lambda r:r['evaluated'])
            summary['body_hits']=avg(lambda r:r['tails'])
        answer[mode]=summary
    return n,answer

if __name__=='__main__':
    print(json.dumps(dict(sorted(check(folder) for folder in sys.argv[1:])),indent=2))
