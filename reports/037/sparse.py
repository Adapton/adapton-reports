"""Verify sparse browser sessions, including the exact sequence of binding positions."""
import gzip
import json
import sys
from pathlib import Path

from nested import audit


def read_batches(paths):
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
    return batches


def summarize_batches(batches):
    results = dict(audit(batch, last_use=True, sparse=True) for batch in batches.values())
    assert set(results) == {'400-forward', '1000-reverse'}
    return results


def load(paths):
    batches = read_batches(paths)
    assert batches['chain400'][0]['original'] == '0f0059c8c111915cd1dfd28dd71da3d361fd823a2eacaa639d47dbcc3da575d4'
    assert batches['chain1000'][0]['original'] == '24e91a9af01c0e012b8eae98475484804f2d752ebf28e49179ce5b733830ec28'
    return summarize_batches(batches)


def recorded():
    return load([Path(__file__).with_name('sparse.jsonl.gz')])


if __name__ == '__main__':
    print(json.dumps(load(list(map(Path, sys.argv[1:]))) if sys.argv[1:] else recorded(), indent=2))
