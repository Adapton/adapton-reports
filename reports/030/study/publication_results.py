"""Summarize matched end-to-end publication timings in microseconds."""
import json
from itertools import accumulate
from statistics import median, quantiles
from pathlib import Path


def table():
    data = json.loads(Path(__file__).with_name('semantic.json').read_text())
    labels = dict(fresh='Fresh',adapton='adapton-ml',latest='Incremental · ordered read',
                  twice='Incremental · two passes')
    assert set(data)==set(labels)
    rows = []
    for method, label in labels.items():
        runs = data[method]
        assert len(runs)==24 and all(len(r)==121 and all(type(x)==int and x>=0 for x in r) for r in runs)
        totals = [sum(r) for r in runs]
        q1, _, q3 = quantiles(totals,n=4,method='inclusive')
        curve = list(map(median,zip(*map(accumulate,runs))))
        typical = median(x for r in runs for x in r[1:])
        values = [curve[0], typical, curve[1], curve[2], curve[120]]
        cells = ''.join(f'<td>{x/1000:,.2f}</td>' for x in values)
        rows.append(f'<tr><td>{label}</td>{cells}<td>{q1/1000:.2f}–{q3/1000:.2f}</td></tr>')
    return '\n'.join(rows)
