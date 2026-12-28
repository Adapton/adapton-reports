"""Audit two-input replays and verify the specific errors in the incomplete contexts."""
import json
import sys
from pathlib import Path

from sparse import read_batches, summarize_batches


def load(paths):
    batches = read_batches(paths)
    assert batches['chain400'][0]['original'] == 'e1a4358d2240e7f37ea4f007c4fbb66d15ceee6bf715c999a487fbc814ab0cd4'
    assert batches['chain1000'][0]['original'] == '5a9464ee230bd9d5db097269b026012bfe36bd9a7156615a5942de6d438c1dec'
    small = batches['chain400']
    assert len(small) == 7
    controls = small[:2]
    batches['chain400'] = small[2:]
    results = summarize_batches(batches)
    ref = batches['chain400'][1]
    assert ref['policy'].startswith('Prefix-') and ref['policy'].endswith('Direct')
    for control, differences in zip(controls, ([0, 0, 0, 1, 1, 1, 1], [0, 0, 0, -1, 0, -1, 0])):
        assert control['original'] == ref['original']
        assert control['policy'] == ref['policy']
        for row, good, delta in zip(control['rows'], ref['rows'], differences, strict=True):
            assert all(row[k] == good[k] for k in ('kind', 'keys', 'sha', 'visitedSteps'))
            assert row['diag'] == [good['diag'][0] + delta, *good['diag'][1:]]
            visible, hidden = row['audit']['1'], row['audit']['2']
            assert visible['diag']['ok'] and visible['elab']['ok'] and hidden['elab']['ok']
            assert hidden['expected'] == good['audit']['2']['expected']
            assert hidden['n'] == hidden['expected'] + delta
            assert hidden['diag']['ok'] == (delta == 0)
    return results


def recorded():
    return load([Path(__file__).with_name('two-inputs.jsonl.gz')])


if __name__ == '__main__':
    print(json.dumps(load(list(map(Path, sys.argv[1:]))) if sys.argv[1:] else recorded(), indent=2))
