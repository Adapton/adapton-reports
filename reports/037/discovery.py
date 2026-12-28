"""Check the synthetic-body controls and the reader found on each rename."""
import gzip
import json
from pathlib import Path
from statistics import mean

from rename import verify


def audit():
    with gzip.open(Path(__file__).with_name('discovery.jsonl.gz'), 'rt') as data:
        probe, *sessions = map(json.loads, data)
    verify([probe], ['NestedDS'])
    for r, second in zip(probe['rows'], ['a', 'a0', 'a', 'ax', 'a', 'ax'], strict=True):
        for call in r['nested']:
            for fields, name in zip(call['record'], ['a', second], strict=True):
                # Item map, combined map, fresh hole, closed literal.
                assert list(map(json.loads, fields)) == [0, 0, 0, [0, [0, [0, name]], 0]]

    assert len(sessions) == 4
    table = []
    for reader, batch in [(99, sessions[:2]), (199, sessions[2:])]:
        metrics = verify(batch, ['PrefixDirect', 'StandingDirect'], reader)
        for session, (label, _, inside, frame) in zip(batch, metrics, strict=True):
            rows = session['rows']
            for i, row in enumerate(rows):
                plan = row['plan']
                assert plan['edit'] == 1 and plan['far'] == 2 * reader
                assert plan['name'] == 'a' and plan['reads'] == 399
                assert (plan['from'], plan['to']) == (i % 2, 1 - i % 2)
                assert 0 <= plan['ms'] <= row['settled']
            scan = mean(r['plan']['ms'] for r in rows)
            table.append([label, str(2 * reader + 1), f'{scan:.1f}', inside, frame])
    return table


if __name__ == '__main__':
    for record in audit():
        print(*record)
