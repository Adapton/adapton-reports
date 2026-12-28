"""Audit maintained bindings and paired, post-frame plan calculations."""
import gzip
import json
from pathlib import Path
from rename import verify


def audit():
    with gzip.open(Path(__file__).with_name('indexed.jsonl.gz'), 'rt') as f:
        sessions = list(map(json.loads, f))
    assert len(sessions) == 4
    table = []
    order = ['PrefixDirect', 'StandingDirect']
    for pos, batch, modes in [(99, sessions[:2], order), (199, sessions[2:], order[::-1])]:
        for s, mode in zip(batch, verify(batch, modes, pos), strict=True):
            build = s['rows'][0]['plan']['build']
            indexed, scans = [], []
            for i, row in enumerate(s['rows']):
                p = row['plan']
                assert p['edit'] == 1 and p['far'] == 2 * pos and p['name'] == 'a'
                assert (p['from'], p['to']) == (i % 2, 1 - i % 2)
                assert p['build'] == build and p['binders'] == 2 and p['reads'] == 1
                assert row['allResolved'] and len(row['paired']) == 4
                for update, rescan in row['paired']:
                    assert update >= 0 and rescan > 0
                    indexed.append(update)
                    scans.append(rescan)
            table.append([mode[0], str(2 * pos + 1), f'{build:.1f}',
                          f'{sum(indexed):.1f}', f'{sum(scans):.1f}'])
    return table


if __name__ == '__main__':
    for entry in audit():
        print(*entry)
