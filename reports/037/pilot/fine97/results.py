from pathlib import Path
import json,statistics
methods=['Fresh','Ordinary','Adapton','Inner','Fine']
def read(size,count=0,root=Path(".")):
    runs=json.loads((root / Path(f'chain{1280+size}-97-deep-{count}-fine/rows.jsonl')).read_text())['replay']
    assert len(runs)==(5 if count else 55)
    assert [r['method'] for r in runs[:5]]==methods
    for idx,r in enumerate(runs):
        assert r['audit']==(idx<5) and len(r['actions'])==6
        for j,a in enumerate(r['actions']):
            fine=r['method']=='Fine'
            if fine:
                q=a['work']['inner']
                assert q['checked']==(size*2 if j==0 else 2 if j==1 else 4),q
                assert q['finished']==(0 if j==1 else size*2)
            if idx<5:
                c=a['contexts']
                assert c['missing']==c['input']==c['stale']==0 and c['count']==216
                assert a['check']['diag']['ok'] and a['check']['elab']['ok']
                if r['method'] in ('Inner','Fine'):assert a['innerExpressions']>size
                if count and j==1 and fine:assert a['unique']==a['lets']==0
    if count:return runs
    for m in methods:
        assert sorted(k%5 for k,r in enumerate(runs[5:]) if r['method']==m)==[0,0,1,1,2,2,3,3,4,4]
    return runs[5:]
def summarize(size,root=Path(".")):
    runs=read(size,root=root)
    for m in methods:
        actions=[r['actions'] for r in runs if r['method']==m]
        yield [round(statistics.median(a[j]['ms'] for a in actions for j in group),3) for group in [[0],[1],range(2,6)]]
if __name__=='__main__':
    print('Audit',read(200,1)[4]['actions'][1]['innerExpressions'])
    for n in (5,50,200):
        for m,v in zip(methods,summarize(n)): print(n,m,*v)
