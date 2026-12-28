"""Check each browser replay at the shared nested boundary. Use Python without -O."""
import json
import sys
from pathlib import Path
from statistics import mean


def check(folder):
    sessions = list(map(json.loads, (Path(folder) / 'rows.jsonl').read_text().splitlines()))
    return audit(sessions)


def audit(sessions, *, last_use=False, later=False, sparse=False):
    n = int(sessions[0]['name'].removeprefix('chain'))
    results = {}
    signature = None
    for session in sessions:
        assert session['name'] == f'chain{n}'
        mode = session['policy'].split('-')[0]
        direct = sparse and session['policy'].endswith('Direct')
        label = mode + ('Direct' if direct else '')
        rows = session['rows']
        trace = session['original'], [(r['kind'], r['keys'], r['sha'], r['diag']) for r in rows]
        if signature is None:
            signature = trace
        assert trace == signature
        assert [r['kind'] for r in rows] == ['preserve'] * 3 + ['float', 'int'] * 2
        assert rows[2]['sha'] == rows[4]['sha'] == rows[6]['sha']
        assert rows[3]['sha'] == rows[5]['sha'] != rows[2]['sha']
        actions = []
        for r in rows:
            calls = r['nested']
            assert all(c['method'] == mode for c in calls)
            assert [c['pass'] for c in calls] == [1, 2]
            refreshes = [e['args'][:4] for e in r['events'] if e['name'] == 'refresh']
            assert len(refreshes) == r['refreshes'] >= 1
            assert all(counts == r['diag'] for counts in refreshes)
            preserve = r['kind'] == 'preserve'
            if later:
                assert r['diag'] == ([3, 1, 2, 1] if r['kind'] == 'float' else [1, 1, 0, 1])
            else:
                assert r['diag'] == ([2, 0, 1, 0] if r['kind'] == 'float' else [1, 0, 0, 0])
            if sparse:
                if mode == 'NestedDS':
                    steps_taken = []
                elif preserve:
                    steps_taken = [0]
                elif direct:
                    steps_taken = [0, 1, n - 2]
                else:
                    steps_taken = list(range(n - 1))
                assert r['visitedSteps'] == steps_taken * 2
            if mode == 'NestedDS':
                assert all(c['warm'] and c['visited'] == n + 1 for c in calls)
                assert all(c['analyzed'] == (1 if preserve else 3) for c in calls)
            elif mode in ('Prefix', 'Standing'):
                if sparse:
                    # Direct invokes the reader inside step 1, outside the context comparison.
                    steps = 2 if direct else n - 1
                else:
                    steps = (12 if later else 4) if last_use else n
                assert r['reasons'].get('4', 0) == (0 if preserve else 2 * (steps - 1))
                assert r['tails'] == r['cuts'] == (2 if preserve or last_use else 0)
                expected = 2 * len(steps_taken) if sparse else (2 if preserve else 2 * steps)
                assert r['evaluated'] == expected
            assert [c['hidden'] for c in r['cells']] == [1, 0] * len(refreshes)
            assert all(c['ds'] for c in r['cells'])
            # The audit list is read after the counter. Keep late requests too.
            late = len(r['parseChecks']) - r['identity'].get('partial', 0)
            assert late >= 0
            assert all(p['syntax'] and p['snapshot'] for p in r['parseChecks'])
            assert set(r['audit']) == {'1', '2'}
            for lane, c in r['audit'].items():
                assert c['hasType'] and c['sameType'] == (r['kind'] != 'float')
                assert c['diag']['ok'] and c['elab']['ok'] and c['root'] == 16
                assert c['n'] == c['expected'] == sum(r['diag'][2:] if lane == '1' else r['diag'][:2])
            actions.append(dict(kind=r['kind'], refreshes=len(refreshes), late=late, sha=r['sha'], counts=r['diag'], calls=calls,
                                nested=sum(c['ms'] for c in calls), checking=sum(r['checks']),
                                frame=r['settled'], cells=r['audit'], syntax=len(r['parseChecks']),
                                misses=r['reasons'], evaluated=r['evaluated'], cuts=r['cuts'], hits=r['tails']))
        assert label not in results
        results[label] = {'actions': actions}
        for key, group in [('preserve', actions[:3]), ('change', actions[3:])]:
            results[label][key] = {k: round(mean(a[k] for a in group), 3)
                                  for k in ['nested', 'checking', 'frame', 'evaluated', 'cuts', 'hits']}
    order = list(results)
    modes = ['Original', 'Prefix', 'Standing', 'NestedDS']
    if last_use:
        modes = modes[1:]
    if sparse:
        assert last_use and not later
        modes = ['Prefix', 'PrefixDirect', 'NestedDS', 'StandingDirect', 'Standing']
    if later:
        assert last_use and order == ['Prefix', 'Standing']
        return f'{n}-later', results
    if order == modes:
        direction = 'forward'
    else:
        assert order == modes[::-1]
        direction = 'reverse'
    return f'{n}-{direction}', results


if __name__ == '__main__':
    replays = dict(check(d) for d in sys.argv[1:])
    assert len(replays) == len(sys.argv) - 1
    for label, replay in replays.items():
        if label.endswith('-reverse'):
            other = replays[label.replace('-reverse', '-forward')]
            for mode in replay:
                def signature(r):
                    return [(a['sha'], a['counts']) for a in r[mode]['actions']]
                assert signature(replay) == signature(other)
    print(json.dumps(dict(sorted(replays.items())), separators=(',', ':')))
