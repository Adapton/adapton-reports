"""Check the counted native context pilot. No elapsed times are recorded."""
import csv
import gzip
from itertools import product
from pathlib import Path


def audit():
    results = {}
    with gzip.open(Path(__file__).with_name('scope.tsv.gz'), 'rt') as f:
        for row in csv.reader(f, delimiter='\t'):
            layout, _, _, _, _, shape, k, depth, edit, nv, nc, visits, checks, widths = row
            key = layout, shape, int(k), int(depth), edit
            assert key not in results
            seen, evaluated, sizes = [[int(x) for x in s.split(',') if x]
                                      for s in (visits, checks, widths)]
            assert len(seen) == int(nv) and len(evaluated) == int(nc)
            assert all(0 <= i <= 400 for i in seen + evaluated)
            if edit == 'build':
                assert sum(sizes) == 401 and min(sizes) > 0
                assert sorted(seen) == sorted(evaluated) == list(range(401))
            if edit == 'clean':
                assert not seen and not evaluated
            if shape == 'sparse' and edit == 'type' and int(depth) >= 0:
                assert sorted(evaluated) == [0, 1, 398]
            if shape in ('shadow', 'missing') and edit in ('rename', 'identity'):
                assert 398 in evaluated
            results[key] = len(seen), len(evaluated)
    pairs = product(('full', 'root', 'lookup'), ('chain', 'sparse', 'shadow', 'missing'),
                    (0, 1, 3, 5), (-1, 0, 3, 6, 9))
    assert set(results) == {(*p, action) for p in pairs for action in
                           ('build', 'clean', 'type', 'restore', 'identity',
                            'digit' if p[1] in ('chain', 'sparse') else 'rename')}
    for layout, expected in [('full', (399, 399)), ('root', (399, 32)), ('lookup', (23, 32))]:
        assert tuple(results[layout, case, 0, 9, 'rename'][0]
                     for case in ('shadow', 'missing')) == expected
    return [[str(k)] + [str(results['full', 'sparse', k, d, 'type'][0])
                        for d in (-1, 0, 3, 6, 9)] for k in (0, 1, 3, 5)]


if __name__ == '__main__':
    print(audit())
