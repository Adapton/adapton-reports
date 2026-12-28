"""Verify the exported runtime snapshots and event streams in the graph viewer."""
from collections import Counter
import json
from pathlib import Path


def audit_graph(graph):
    nodes, edges = graph['nodes'], graph['edges']
    assert graph['counts'] == [len(nodes), len(nodes), len(edges)]
    assert len(set(map(tuple, nodes))) == len(nodes)
    groups = {group for group, _, _ in nodes}
    prefix = any(role == 'join' for _, role, _ in nodes)
    assert all(a in groups and a > 0 for a in groups)
    roles = ['input', 'output', 'step'] + (['join'] if prefix else [])
    expected = {(g, role, i) for g in groups for role in roles for i in range(400)}
    expected.update((g, role, -1) for g in groups for role in ['context', 'seed'])
    assert set(map(tuple, nodes)) == expected
    deps = {i: [] for i in range(len(nodes))}
    for a, b, kind in edges:
        assert a in deps and b in deps
        group, role, i = nodes[a]
        other, target, j = nodes[b]
        assert group == other
        if role == 'join':
            assert kind == 1 and (target == 'join' or (target == 'step' and i == j))
        else:
            assert role == 'step'
            assert (kind, target, j) in {(4, 'output', i), (0, 'input', i),
                                         (0, 'output' if i else 'context', i - 1)}
        deps[a].append(b)
    for i, (_, role, _) in enumerate(nodes):
        if role == 'step':
            assert len(set(deps[i])) == len(deps[i]) == 3
        elif role == 'join':
            assert sum(nodes[b][1] == 'step' for b in deps[i]) == 1
        else:
            assert not deps[i]
    # Each tree is a binary in-order demand traversal. The chain remains sequential.
    for group in groups if prefix else []:
        joins = {i for i, (g, role, _) in enumerate(nodes) if g == group and role == 'join'}
        roots = joins.difference(b for a in joins for b in deps[a])
        assert len(roots) == 1
        seen = set()
        def visit(i, lo, hi):
            k = nodes[i][2]
            assert i not in seen and lo <= k < hi
            seen.add(i)
            children = [b for b in deps[i] if b in joins]
            assert len(children) <= 2
            for child in children:
                if nodes[child][2] < k:
                    visit(child, lo, k)
                else:
                    visit(child, k + 1, hi)
        visit(roots.pop(), 0, 400)
        assert seen == joins and sum(len(deps[i]) for i in joins) == 799


def audit():
    text = Path(__file__).with_name('graphs-data.js').read_text()
    data = json.loads(text.removeprefix('const captures = ').removesuffix(';\n'))
    graphs = data['graphs']
    for graph in graphs:
        audit_graph(graph)
    counts = Counter()
    for run in data['runs']:
        for edit in run['edits']:
            nodes = graphs[edit['graph']]['nodes']
            assert any(role == 'join' for _, role, _ in nodes) == run['policy'].startswith('Prefix')
            for event, i in edit['events']:
                assert 0 <= i < len(nodes)
                assert nodes[i][1] in (['input', 'context', 'output', 'seed'], ['join', 'step'], ['join', 'step'])[event]
            counts[run['code']] += 1
    assert len(counts) == 11 and len(data['runs']) == 30 and sum(counts.values()) == 116
    assert set(range(len(graphs))) == {e['graph'] for run in data['runs'] for e in run['edits']}
    return len(data['runs']), sum(counts.values()), len(graphs)


if __name__ == '__main__':
    print('Sessions, edits, snapshots', audit())
