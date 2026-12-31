"""Pack the three unmodified JSONL streams after checking trace coverage."""
import json
from pathlib import Path
import sys


def load(path, kind):
    data = [json.loads(line) for line in Path(path).read_text().splitlines()]
    cases = set()
    for row in data:
        n, demand, seed, runs = row[:4]
        assert n in (10000, 50000, 100000, 500000, 1000000)
        assert demand in ('first', '10', '25', '50', '100')
        assert 12345 <= seed <= 12347
        case = (n, demand, seed)
        if kind == 'counts':
            assert runs in ('adapton', 'rope')
            case += (runs,)
            assert len(row[4]) == 129
            assert all(len(x) == 3 and min(x) >= 0 for x in row[4])
        else:
            clients = ('fresh', 'adapton', 'rope')
            assert len(runs) == 9
            assert {(i, c) for i, c, _ in runs} == {(i, c) for i in range(3) for c in clients}
            assert all(len(t) == 129 and t[0] > 0 and t == sorted(t) for _, _, t in runs)
            if kind == 'tune':
                k, sizes = row[4:6]
                assert abs(k - (10 if demand == 'first' else 9)) <= 1
                assert len(sizes) == 130 and 1 <= sizes[0] <= n
                rank = 1 if demand == 'first' else n * int(demand) // 100
                assert all(rank <= length <= n for length in sizes[1:])
                case += (k,)
        assert case not in cases, case
        cases.add(case)
    assert len(cases) == {'times': 75, 'counts': 150, 'tune': 225}[kind]
    # The viewer pairs matching seeds across K and clients.
    return sorted(data, key=lambda row: (row[0], row[1], row[2]))


if __name__ == '__main__':
    if len(sys.argv) != 4 or not __debug__:
        raise SystemExit('python3 assemble.py scale45.jsonl counts45.jsonl tune45.jsonl > scale.json')
    result = {kind: load(path, kind) for kind, path in zip(('times', 'counts', 'tune'), sys.argv[1:])}
    print(json.dumps(result, separators=(',', ':')))
