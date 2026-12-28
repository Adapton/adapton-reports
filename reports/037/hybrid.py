"""Verify fast-paste sessions and measure strict leads through edit 31."""
import gzip
import json
from pathlib import Path
from statistics import median

import extended


def audit():
    data = json.loads(gzip.decompress(Path(__file__).with_name('hybrid.json.gz').read_bytes()))
    reference = extended.load()[0][1, 'NestedDS']
    methods = ['NestedDS', 'Prefix', 'Standing']
    order = [(t, m) for t in (1, 2, 0) for m in (methods[::-1] if t == 2 else methods)]
    timing = {}
    for run, key in zip(data, order, strict=True):
        trial, method = key
        assert (run['trial'], run['method']) == key
        for phase, line in zip(('start', 'end'), run['power'], strict=True):
            assert line.startswith(f'POWER {phase} {trial} {method}-')
            assert line.endswith("['1', 'balanced'] 140.0.7339.16")
        extended.check(run, reference, 31)
        samples = run['samples']
        assert samples[0]['path'] == ['selected', 'linear']
        assert samples[0]['events'][-1]['args'][:4] == [1, 0, 0, 0]
        for s, expected in zip(samples, reference, strict=True):
            assert s['cells'][1]['ds']
            assert s['events'][0]['args'] == expected['events'][0]['args']
        if trial:
            timing[key] = samples
        else:
            for s in samples[1:]:
                assert all(all(c.values()) for c in s['parseChecks'])
                assert all(lane['root'] == 16 for lane in s['audit'].values())
    totals, _, curves = extended.compare(timing)
    rows = []
    for order, name, paste, edits, total, sustained in totals:
        method = 'NestedDS' if name == 'DefStatics' else name
        samples = timing[int(order), method]
        typical = median(s['elapsed'] for s in samples[1:])
        first = margin = '—'
        if method != 'NestedDS':
            curve = curves[int(order), method]
            first = next((str(i) for i, v in enumerate(curve) if v > 0), 'none')
            margin = f'{curve[-1]:+.1f}'
            assert sustained == next((str(i) for i in range(len(curve))
                                      if min(curve[i:]) > 0), 'none')
        rows.append([order, name, paste, edits, total, f'{typical:.1f}', first, sustained, margin])
    return rows, curves


if __name__ == '__main__':
    for row in audit()[0]:
        print(*row)
