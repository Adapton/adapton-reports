"""Check the whole-buffer paste pairs and split the separate warm replay by edit."""
import json
from pathlib import Path
from statistics import median


def paste():
    runs = json.loads(Path(__file__).with_name('paste.json').read_text())
    assert len(runs) == 8
    rows, pairs = [], []
    for index, run in enumerate(runs):
        pair = index // 2 + 1
        fast = index % 4 in (1, 2)
        assert run['pair'] == pair and run['method'] == ('selected' if fast else 'original')
        assert run['power'][::2] == ['1', 'balanced']
        assert run['chars'] == 7964 and run['browser'] == '140.0.7339.16'
        undo, redo = run['history']
        assert run['history'] == runs[0]['history']
        assert undo['key'] == 'Control+z' and undo['sha'] == run['prior']
        assert redo['key'] == 'Control+Shift+z'
        assert redo['sha'] == 'e1a4358d2240e7f37ea4f007c4fbb66d15ceee6bf715c999a487fbc814ab0cd4'
        key, = [e for e in run['events'] if e['name'] == 'key']
        assert key['args'] == ['v']
        refresh = [e for e in run['events'] if e['name'] == 'refresh'][-1]
        assert refresh['args'][:4] == redo['diag'] == [1, 0, 0, 0]
        assert run['elapsed'] == refresh['frame'] - key['t']
        marks = {k: t - key['t'] for k, t, _ in run['marks']}
        path = ['selection', 'linear'] if fast else ['fallback', 'zipper']
        assert [k for k in marks if k in ('selection','linear','fallback','zipper')] == path
        assert 0 < marks[path[0]] < marks[path[1]] < marks['finished'] < run['elapsed']
        if index % 2 == 0:
            pairs.append({})
        pairs[-1][fast] = [marks['finished'], run['elapsed']]
    for i, values in enumerate(pairs, 1):
        rows.append([str(i), 'Original' if i % 2 else 'Selected'] +
                    [f'{x:,.1f}' for x in values[False] + values[True]])
    ratio = median(p[False][1] / p[True][1] for p in pairs)
    medians = " to ".join(f"{median(p[v][1] for p in pairs)/1000:.2f} seconds" for v in (False, True))
    return rows, f'{ratio:.1f}×', medians


def warm(runs):
    rows = []
    for order in (1, 2):
        for method in ('NestedDS', 'Prefix', 'Standing'):
            samples = runs[order, method][1:]
            assert len(samples) == 31
            assert all(s["cells"][1]["ds"] for s in samples)
            groups = [samples[:3], samples[3:]]
            assert all((s['kind'] == 'preserve') == (i < 3) for i, s in enumerate(samples))
            rows.append([str(order), 'DefStatics' if method == 'NestedDS' else method] +
                        [f"{sum(s['elapsed'] for s in g):,.1f}" for g in groups])
    return rows


if __name__ == '__main__':
    import extended
    print(paste())
    print(warm(extended.load()[0]))
