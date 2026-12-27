"""Audit the two local replay orders and report action means, in ms."""
import gzip
import json
import sys
from pathlib import Path
from statistics import mean


def summarize(paths):
    expected = ['Prefix', 'Standing', 'Standing', 'Prefix']
    kinds = ['last', 'last', 'last undo', 'last redo', 'last',
             'first', 'first', 'first undo', 'first redo', 'first', 'invalid', 'recover']
    sessions = []
    for path in paths:
        reader = gzip.open if path.suffix == '.gz' else open
        with reader(path, 'rt') as source:
            sessions.extend(map(json.loads, source))
    assert len(sessions) == 4
    results = []
    trace = None
    for mode, session in zip(expected, sessions):
        assert session['name'] == 'chain400' and session['gap'] == 65
        assert session['policy'] == mode + '-ReuseSlotsCutTailIdentityPartialUserDS'
        rows = session['rows']
        assert [r['kind'] for r in rows] == kinds
        signature = session['original'], [(r['keys'], r['sha'], r['diag']) for r in rows]
        if trace is not None:
            assert signature == trace
        trace = signature
        assert rows[-1]['diag'] == rows[-3]['diag'] != rows[-2]['diag']
        assert rows[-1]['sha'] == rows[-3]['sha']
        for r in rows:
            assert r['refreshes'] == 1
            assert r['dispatch'] == ([1, 0] if mode == 'Prefix' else [0, 1])
            assert [(c['hidden'], c['ds']) for c in r['cells']] == [(1, False), (0, True)]
            assert len(r['parseChecks']) == r['identity'].get('partial', 0)
            assert all(c['syntax'] and c['snapshot'] for c in r['parseChecks'])
            assert set(r['audit']) == {'2'}
            audit = r['audit']['2']
            assert audit['diag']['ok'] and audit['elab']['ok'] and audit['root'] == 16
            assert audit['n'] == audit['expected'] == sum(r['diag'][:2])
            if r['kind'].startswith('first'):
                assert (r['evaluated'], r['cuts'], r['tails']) == (2, 1, 1)
            if r['kind'] in ('invalid', 'recover'):
                assert (r['evaluated'], r['cuts'], r['tails']) == (401, 0, 0)
        result = {'mode': mode, 'comparisons': len(rows), 'parses': sum(len(r['parseChecks']) for r in rows)}
        for kind in ('first', 'last', 'invalid', 'recover'):
            group = [r for r in rows if r['kind'] == kind]
            result[kind] = {
                'checking': mean(sum(r['checks']) for r in group),
                'hidden': mean(r['cells'][0]['ms'] for r in group),
                'frame': mean(r['settled'] for r in group),
                'evaluated': [r['evaluated'] for r in group],
                'cuts': [r['cuts'] for r in group],
                'tails': [r['tails'] for r in group],
            }
        results.append(result)
    return results


if __name__ == '__main__':
    paths = list(map(Path, sys.argv[1:])) or [Path(__file__).with_name('scheduling.jsonl.gz')]
    print(json.dumps(summarize(paths), indent=2))
