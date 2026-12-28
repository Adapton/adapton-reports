"""Audit the six binding changes and summarize each schedule in replay order."""
import gzip
import json
from pathlib import Path
from statistics import mean


def sources(reader=199):
    from hashlib import sha256
    lines = ['let a = 1.5 in', 'let a0 = 1 in']
    for i in range(1, 200):
        rhs = 'a + 1' if i == reader else '1'
        prev = f' + b{i-1}' if i > 1 else ''
        lines.extend([f'let a{i} = {rhs} in', f'let b{i} = a{i}{prev} in'])
    text = '\n'.join(lines + ['b199 + 5'])
    return {name: sha256(text.replace('let a0 =', f'let {name} =').encode()).hexdigest()
            for name in ('a0', 'a', 'ax')}


def audit():
    with gzip.open(Path(__file__).with_name('rename.jsonl.gz'), 'rt') as data:
        sessions = list(map(json.loads, data))
    modes = ['NestedDS', 'Prefix', 'PrefixDirect', 'Standing', 'StandingDirect']
    return verify(sessions, modes)


def verify(sessions, modes, reader=199):
    keys = ['Backspace', 'Control+z', 'Control+Shift+z', 'x', 'Control+z', 'Control+Shift+z']
    names = ['a', 'a0', 'a', 'ax', 'a', 'ax']
    hashes = sources(reader)
    summary = []
    for mode, session in zip(modes, sessions, strict=True):
        direct = mode.endswith('Direct')
        method = mode.removesuffix('Direct')
        ds = method == 'NestedDS'
        assert session['original'] == hashes['a0']
        assert session['policy'] == method + '-ReuseSlotsIdentityStable' + ('Direct' if direct else '')
        rows = session['rows']
        for r, name, key in zip(rows, names, keys, strict=True):
            assert r['keys'] == [key] and r['sha'] == hashes[name]
            error = int(name != 'a')
            assert r['diag'] == [1 + error, int(not ds), error, 1]
            refresh = [e['args'][:4] for e in r['events'] if e['name'] == 'refresh']
            assert len(refresh) == r['refreshes'] > 0 and all(x == r['diag'] for x in refresh)
            assert set(r['audit']) == {'1', '2'}
            for lane, cell in r['audit'].items():
                missing = ds and lane == '2'
                assert cell['elab']['ok'] and cell['hasType'] and cell['root'] == 16
                assert cell['diag']['ok'] == (not missing) and cell['extra'] == 0
                assert cell['expected'] == int(lane) + error
                assert cell['n'] == cell['expected'] - missing
                warning = json.dumps([0, [0, [0, name]], 0], separators=(',', ':'))
                assert cell['missing'] == ([[5, 2, warning]] if missing else [])
            calls = r['nested']
            assert [c['pass'] for c in calls] == [1, 2]
            assert all(c['method'] == method for c in calls)
            if ds:
                assert all(c['warm'] and c['visited'] == 401 and c['analyzed'] == 2 for c in calls)
            else:
                steps = [1, 2 * reader] if direct else list(range(1, 400))
                assert r['visitedSteps'] == steps * 2
                assert r['evaluated'] == 2 * len(steps) and r['cuts'] == 2 * direct
        label = 'Nested DefStatics*' if ds else method + (' jump' if direct else ' walk')
        inside = mean(sum(c['ms'] for c in r['nested']) for r in rows)
        frame = mean(r['settled'] for r in rows)
        summary.append([label, '2' if ds or direct else '399', f'{inside:.1f}', f'{frame:.0f}'])
    return summary


if __name__ == '__main__':
    for record in audit():
        print(*record)
