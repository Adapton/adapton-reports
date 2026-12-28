"""Verify sparse browser sessions, including the exact sequence of binding positions."""
import gzip
import json
import sys
from pathlib import Path

from nested import audit


def load(paths):
    batches = {}
    for path in paths:
        reader = gzip.open if path.suffix == '.gz' else open
        with reader(path, 'rt') as stream:
            for line in stream:
                session = json.loads(line)
                assert session['gap'] == 65
                suffix = session['policy'].partition('-')[2]
                assert suffix in ('ReuseSlotsCutTailIdentityPartialStable',
                                  'ReuseSlotsCutTailIdentityPartialStableDirect')
                batches.setdefault(session['name'], []).append(session)
    assert set(batches) == {'chain400', 'chain1000'}
    results = dict(audit(batch, last_use=True, sparse=True) for batch in batches.values())
    assert set(results) == {'400-forward', '1000-reverse'}
    return results


def recorded():
    return load([Path(__file__).with_name('sparse.jsonl.gz')])


if __name__ == '__main__':
    print(json.dumps(load(list(map(Path, sys.argv[1:]))) if sys.argv[1:] else recorded(), indent=2))
