"""Audit the matched chunk replays, keeping executed slots separate from checks."""
import gzip
import json
from pathlib import Path


def audit():
    path = Path(__file__).with_name('chunks.json.gz')
    data = json.loads(gzip.decompress(path.read_bytes()))
    rows = []
    seen = set()
    for a, b in zip(data['level'], data['stable'], strict=True):
        key = a['level'], a['schedule']
        assert key not in seen
        seen.add(key)
        for field in ('initial', 'bounds', 'level', 'schedule'):
            assert a[field] == b[field]
        bounds = a['bounds']
        assert len(bounds) == 2
        for lane in bounds:
            cursor = 0
            for start, end in lane:
                assert start == cursor < end <= 400
                cursor = end
            assert cursor == 400
        first = [lane[0][1] for lane in bounds]
        before = sum(1 if width == 1 else 400 for width in first)
        for old, new, kind in zip(a['edits'], b['edits'],
                                  ['preserve'] * 3 + ['float', 'int'] * 2, strict=True):
            assert old['sha'] == new['sha'] and old['diag'] == new['diag']
            for edit, visits in [(old, before), (new, sum(first))]:
                assert edit['kind'] == kind
                assert set(edit['audit']) == {'1', '2'}
                for check in edit['audit'].values():
                    assert check['diag']['ok'] and check['elab']['ok']
                    assert check['hasType'] and check['sameType'] == (kind != 'float')
                expected = visits if kind == 'preserve' else 800
                assert sum(edit['chunks']) == edit['evaluated'] + edit['reuses'] == expected
                assert edit['evaluated'] == (2 if kind == 'preserve' else 800)
            if kind == 'preserve':
                assert sorted(new['chunks']) == sorted(first)
        rows.append([*key, ' + '.join(map(str, first)), before, sum(first)])
    assert seen == {(k, s) for k in (0, 1, 3, 5) for s in ('Prefix', 'Standing')}
    return rows


if __name__ == '__main__':
    for row in audit():
        print(*row)
