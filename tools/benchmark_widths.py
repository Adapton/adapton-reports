"""Build the dashboard's Report 45 reference from the timed width sweep."""
import argparse
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1] / 'reports'


def curve(rows):
    return [median(column) for column in zip(*rows, strict=True)]


def build():
    groups = {}
    for n, demand, seed, traces, k, lengths, *_ in json.loads((ROOT/'045/scale.json').read_text())['tune']:
        assert len(lengths) == 130
        block = groups.setdefault((n, demand, k), {})
        assert seed not in block
        block[seed] = {}
        for client in ('fresh', 'adapton', 'rope'):
            trials = [line for _, name, line in traces if name == client]
            assert len(trials) == 3 and all(len(t) == 129 for t in trials)
            block[seed][client] = curve(trials)
    assert len(groups) == 75
    out = []
    for (n, demand, k), block in sorted(groups.items()):
        assert len(block) == 3
        lines = {c: curve([row[c] for row in block.values()]) for c in ('fresh','adapton','rope')}
        for client in ('adapton','rope'):
            wins = [r < f for r, f in zip(lines[client], lines['fresh'])]
            first = next((i for i,w in enumerate(wins) if w), None)
            sustained = next((i for i in range(len(wins)) if all(wins[i:])), None)
            out.append(dict(port='rust',size=n,demand=demand,k=k,client=client,first=first,
                            sustained=sustained,speedup=lines['fresh'][-1]/lines[client][-1]))
    return json.dumps(out, separators=(',', ':')) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    path = ROOT/'benchmarks/widths.json'
    if parser.parse_args().check:
        if path.read_text() != build():
            raise SystemExit('Regenerate with python3 tools/benchmark_widths.py')
    else:
        path.write_text(build())
