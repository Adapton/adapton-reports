"""Validate unpooled editor captures before summarizing two balanced sessions."""
from pathlib import Path
import json
from statistics import median

methods = ['Fresh','Ordinary','Adapton','Reads','Inner','Fine']


def capture(size, tag, root):
    path = root / f'chain{1280+size}-97-deep-0-{tag}/rows.jsonl'
    data = json.loads(path.read_text())
    fingerprint = data['original'], [(row['sha'], row['diag']) for row in data['rows']]
    runs = data['replay']
    assert len(runs) == 78 and [r['method'] for r in runs[:6]] == methods
    for idx, run in enumerate(runs):
        method = run['method']
        assert run['audit'] == (idx < 6) and len(run['actions']) == 6
        for j, action in enumerate(run['actions']):
            assert action['ms'] > 0
            if method in ('Reads','Fine'):
                work = action['work']['inner']
                assert work['checked'] == (size*2 if j == 0 else 2 if j == 1 else 4)
                assert work['finished'] == (0 if j == 1 and method == 'Fine' else size*2)
            if idx < 6:
                c = action['contexts']
                assert c['missing'] == c['stale'] == c['input'] == 0 and c['count'] == 216
                assert action['check']['diag']['ok'] and action['check']['elab']['ok']
                if method in ('Reads','Inner','Fine'):
                    assert action['innerExpressions'] == 2*size+4
    for method in methods:
        assert sorted(i%6 for i,r in enumerate(runs[6:]) if r['method']==method) == sorted(list(range(6))*2)
    for j in range(6,78,6):
        assert sorted(r['method'] for r in runs[j:j+6]) == sorted(methods)
    return fingerprint,runs[6:]


def costs(runs):
    for method in methods:
        rows = [[a['ms'] for a in r['actions']] for r in runs if r['method']==method]
        yield [median(row[j] for row in rows for j in cols) for cols in ([0],[1],range(2,6))]+[median(map(sum,rows))]


def summarize(size,root=Path('.')):
    key,first = capture(size,'current',root)
    other,second = capture(size,'repeat',root)
    assert key == other
    for row in costs(first+second):
        yield [round(x,3) for x in row]


if __name__ == '__main__':
    for size in (5,50,200):
        for m,v in zip(methods,summarize(size)):
            print(size,m,*v)
