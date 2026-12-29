"""Control replays use the unmodified five-policy driver and the same edit hashes."""
from pathlib import Path
from statistics import median
import json
from results import capture, summarize


def compare(n,root=Path('.')):
    finger,_=capture(n,'current',root)
    old=json.loads((root/f'chain{1280+n}-97-deep-0-control60/rows.jsonl').read_text())
    assert finger==(old['original'],[(q['sha'],q['diag']) for q in old['rows']])
    runs=old['replay']
    assert len(runs)==55
    for r in runs[:5]:
        assert r['audit']
        for a in r['actions']:
            c=a['contexts']
            assert c['missing']==c['input']==c['stale']==0 and c['count']==216
            assert a['check']['diag']['ok'] and a['check']['elab']['ok']
    for method in ('Fresh','Ordinary','Adapton','Inner','Fine'):
        assert sorted(i%5 for i,r in enumerate(runs[5:]) if r['method']==method)==sorted(list(range(5))*2)
        a=[[v['ms'] for v in r['actions']] for r in runs[5:] if r['method']==method]
        yield [median(row[j] for row in a for j in idx) for idx in [[0],[1],range(2,6)]]+[median(sum(row) for row in a)]


if __name__=='__main__':
    from results import methods
    for n in (5,50,200):
        control=list(compare(n))
        replay=dict(zip(methods,summarize(n),strict=True))
        for m,ref in zip(('Fresh','Ordinary','Adapton','Inner','Fine'),control,strict=True):
            print(n,m,'control',*[round(x,2) for x in ref],'six-way',*replay[m])
