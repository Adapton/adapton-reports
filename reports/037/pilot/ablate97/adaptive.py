from pathlib import Path
import json, statistics
methods=['Fresh','Ordinary','Reads','Lazy','Fine']
def samples(pos):
    data=json.loads(Path(f'chain1330-pos-{pos}-1-0-real/rows.jsonl').read_text())
    rr=data['replay']
    assert [x['method'] for x in rr[:5]]==methods and len(rr)==55
    for idx,run in enumerate(rr):
        method=run['method']
        assert run['audit']==(idx<5) and len(run['actions'])==7
        for i,a in enumerate(run['actions']):
            if idx<5:
                c=a['contexts']
                assert c['missing']==c['stale']==c['input']==0 and c['count']==216
                assert a['check']['diag']['ok'] and a['check']['elab']['ok']
                if method in methods[2:]:assert a['innerExpressions']>100
            if method in methods[2:]:
                q=a['work'].get('inner')
                if method=='Lazy' and i==0:
                    assert q is None
                    continue
                expected=100 if i==0 or (method=='Lazy' and i==1) else (2 if i<3 else 4)
                assert q['checked']==expected,(i,method,q)
                shortcut=(method=='Fine' and i in [1,2]) or (method=='Lazy' and i==2)
                assert q['finished']==(0 if shortcut else 100)
    for method in methods:
        assert sorted(i%5 for i,r in enumerate(rr[5:]) if r['method']==method)==[0,0,1,1,2,2,3,3,4,4]
        yield [[a['ms'] for a in r['actions']] for r in rr[5:] if r['method']==method]
def summary(pos):
    for rows in samples(pos):
        yield [statistics.median(a[i] for a in rows for i in group) for group in [[0],[1],[2],range(3,7)]]+[statistics.median(sum(a[:k]) for a in rows) for k in (2,3,7)]
if __name__=='__main__':
    for pos in [10,40]:
        for method,values in zip(methods,summary(pos)):print(pos,method,*[round(x,2) for x in values])
