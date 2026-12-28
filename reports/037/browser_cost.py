"""Validate the matched two-input sessions and compute all prefix costs in ms."""
from itertools import accumulate
from pathlib import Path
from statistics import mean
import gzip
import json


def audit():
    data = json.loads(gzip.decompress(Path(__file__).with_name('browser-cost.json.gz').read_bytes()))
    methods = ['NestedDS', 'Prefix', 'Standing']
    expected = [(n, m) for n in (1, 2, 0) for m in (methods[::-1] if n == 2 else methods)]
    baseline = None
    times = {}
    for run, (order, method) in zip(data, expected, strict=True):
        assert run['trial'] == order
        assert run['policy'] == method + '-ReuseSlotsCutTailIdentityPartialStable'
        assert run['original'] == 'e1a4358d2240e7f37ea4f007c4fbb66d15ceee6bf715c999a487fbc814ab0cd4'
        samples = run['samples']
        trace = [(s['keys'], s['sha'], s['diag']) for s in samples[1:]]
        if baseline is None:
            baseline = trace
        assert trace == baseline
        hidden, frame = [], []
        for s, kind in zip(samples, ['paste'] + ['preserve']*3 + ['float', 'int']*2, strict=True):
            assert s.get('kind', 'paste') == kind
            events = s['events']
            key, = [e for e in events if e['name'] == 'key']
            refresh, = [e for e in events if e['name'] == 'refresh']
            assert refresh['frame'] - key['t'] == s['elapsed'] > 0
            assert refresh['args'][:4] == ([2, 0, 1, 0] if kind == 'float' else [1, 0, 0, 0])
            calls = s['nested']
            assert [(c['method'], c['pass']) for c in calls] == [(method, 1), (method, 2)]
            hidden.append(sum(c['ms'] for c in calls))
            frame.append(s['elapsed'])
            if kind == 'paste':
                continue
            checks = 1 if kind == 'preserve' else 3
            if method == 'NestedDS':
                assert all(c['warm'] and c['analyzed'] == checks and c['visited'] == 401 for c in calls)
            else:
                assert s['cuts'] == s['evaluated'] == 2*checks and s['tails'] == 2
            if order == 0:
                assert set(s['audit']) == {'1', '2'}
                for lane in s['audit'].values():
                    assert lane['elab']['ok'] and lane['diag']['ok']
                    assert lane['hasType'] and lane['sameType'] == (kind != 'float')
            else:
                assert 'audit' not in s
        if order:
            times[order, method] = hidden, frame
    return times


def rows(times, metric):
    out = []
    for (order, method), pair in times.items():
        xs = pair[metric]
        totals = list(accumulate(xs))
        base = list(accumulate(times[order, 'NestedDS'][metric]))
        lost = [i for i, (a, b) in enumerate(zip(totals, base)) if a >= b]
        lead = 1 + max(lost, default=-1)
        label = 'DefStatics' if method == 'NestedDS' else method
        out.append([str(order), label] +
                   [f'{x:,.1f}' for x in (xs[0], mean(xs[1:4]), mean(xs[4:]), sum(xs[1:]), totals[-1])] +
                   ['—' if method == 'NestedDS' else 'none' if lead == len(xs) else str(lead)])
    return out


if __name__ == '__main__':
    data = audit()
    for metric in (0, 1):
        for r in rows(data, metric):
            print(*r)
