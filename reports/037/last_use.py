"""Validate local nested replays from the original seven actions in both orders."""
import gzip
import json
import sys
from pathlib import Path

from nested import audit


def load(paths):
    sessions = []
    for path in paths:
        reader = gzip.open if path.suffix == '.gz' else open
        with reader(path, 'rt') as stream:
            sessions.extend(map(json.loads, stream))
    assert len(sessions) == 6
    for session in sessions:
        assert session['name'] == 'chain400' and session['gap'] == 65
        assert session['policy'].endswith('-ReuseSlotsCutTailIdentityPartialStable')
        assert session['original'] == sessions[0]['original']
        for row, ref in zip(session['rows'], sessions[0]['rows'], strict=True):
            assert all(row[k] == ref[k] for k in ['keys', 'sha', 'kind', 'diag'])
    result = dict(audit(batch, last_use=True) for batch in (sessions[:3], sessions[3:]))
    assert list(result) == ['400-forward', '400-reverse']
    return result


def check_later():
    with gzip.open(Path(__file__).with_name('later-read.jsonl.gz'), 'rt') as stream:
        sessions = list(map(json.loads, stream))
    assert all(s['name'] == 'chain400' and s['gap'] == 65 for s in sessions)
    return audit(sessions, last_use=True, later=True)[1]


if __name__ == '__main__':
    paths = list(map(Path, sys.argv[1:])) or [Path(__file__).with_name('last-use.jsonl.gz')]
    print(json.dumps(dict(orders=load(paths), later=check_later()), indent=2))
