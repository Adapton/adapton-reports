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
    has_trie = any(role == 'binding' for _, role, _ in nodes)
    if has_trie:
        roles.append('binding')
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
            if target == 'binding':
                assert has_trie and ((kind == 4 and j == i) or (kind == 0 and 0 <= j < i))
                continue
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
    cases = json.loads(Path(__file__).with_name('lookup.json').read_text())
    assert [x['case'] for x in cases] == ['nametrie-Prefix', 'nametrie-Standing', 'neartrie-Prefix']
    for case in cases:
        far = 199 if case['case'].startswith('near') else 399
        sequence = ['preserve'] * 3 + ['float', 'int'] * 2
        for action, row in zip(sequence, case['edits'], strict=True):
            expected = [1] if action == 'preserve' else [1, 2, far]
            assert row['kind'] == action and row['visited'] == expected * 2
            assert row['checked'] == len(row['visited'])
            assert row['reads'] == row['lookupHits']
            assert set(row['audit']) == {'1', '2'}
            for result in row['audit'].values():
                assert result['diag']['ok'] and result['elab']['ok']
                assert result['hasType'] and result['sameType'] == (action != 'float')
    counts = Counter()
    for run in data['runs']:
        for edit in run['edits']:
            nodes = graphs[edit['graph']]['nodes']
            assert any(role == 'join' for _, role, _ in nodes) == run['policy'].startswith('Prefix')
            if run['code'] in ('neartrie', 'nametrie'):
                far = 198 if run['code'] == 'neartrie' else 398
                path = [0] if edit['kind'] == 'preserve' else [0, 1, far]
                ran = [nodes[i][2] for event, i in edit['events']
                       if event == 2 and nodes[i][1] == 'step']
                assert ran == path * 2 and edit['evaluated'] == len(ran)
                edges = graphs[edit['graph']]['edges']
                writes = {tuple(nodes[b]) for a,b,k in edges if k == 4 and nodes[b][1] == 'binding'}
                assert len(writes) == 800
                for group in {n[0] for n in nodes}:
                    readers = {nodes[a][2] for a,b,k in edges
                               if k == 0 and nodes[b] == [group, 'binding', 1]}
                    assert readers == {far}
            for event, i in edit['events']:
                assert 0 <= i < len(nodes)
                assert nodes[i][1] in (['input', 'context', 'output', 'seed', 'binding'], ['join', 'step'], ['join', 'step'])[event]
            counts[run['code']] += 1
    assert len(counts) == 15 and len(data['runs']) == 37 and sum(counts.values()) == 141
    assert set(range(len(graphs))) == {e['graph'] for run in data['runs'] for e in run['edits']}
    return len(data['runs']), sum(counts.values()), len(graphs)


if __name__ == '__main__':
    print('Sessions, edits, snapshots', audit())
