"""Check the shadowing control and both selective repairs against recorded full checks."""
import gzip
import json
from pathlib import Path


def audit():
    with gzip.open(Path(__file__).with_name('shadow.jsonl.gz'), 'rt') as data:
        sessions = list(map(json.loads, data))
    kinds = ['preserve'] * 3 + ['float', 'int'] * 2
    for i, (session, mode) in enumerate(zip(sessions, ['Prefix', 'Prefix', 'Standing'], strict=True)):
        assert session['original'] == 'c641e29dee0994d3295738c7f28631a7cd41b8e93c7edd13fa8e2aff856cafa5'
        assert session['policy'] == mode + '-ReuseSlotsCutTailIdentityPartialStableDirect'
        for row, ref, kind in zip(session['rows'], sessions[1]['rows'], kinds, strict=True):
            assert row['kind'] == kind
            assert all(row[k] == ref[k] for k in ('keys', 'sha'))
            changed = kind != 'preserve'
            assert row['visitedSteps'] == ([0, 1, 398] if changed else [0]) * 2
            assert row['rebound'] == (([0, 1] if i == 0 else [1]) * 2 if changed else [])
            for scope in ('1', '2'):
                result = row['audit'][scope]
                extra = i == 0 and scope == '2' and kind == 'float'
                assert result['elab']['ok']
                assert result['diag']['ok'] == (not extra)
                assert result['expected'] == (scope == '2') + (kind == 'float')
                assert result['n'] == result['expected'] + extra


if __name__ == '__main__':
    audit()
