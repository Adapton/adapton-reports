"""Compile v8 source inputs to small, topologically ordered dependency graphs."""
import json
from pathlib import Path
import compare, check_settled, grid, rename_ref


class Plan:
    def __init__(self):
        self.nodes, self.steps = [], [[]]

    def node(self, op, *args):
        self.nodes.append((op, *args))
        return len(self.nodes)-1

    def var(self, *xs):
        return self.node("var", *xs)

    def fold(self, ids, op="join", linear=False):
        if len(ids) == 1:
            return ids[0]
        mid = 1 if linear else len(ids)//2
        return self.node(op, self.fold(ids[:mid], op, linear), self.fold(ids[mid:], op, linear))

    def write(self, path):
        lines = [' '.join(map(str, node)) for node in self.nodes]
        for step in self.steps:
            lines.extend('set ' + ' '.join(map(str, xs)) for xs in step)
            lines.append('ask')
        path.write_text('\n'.join(lines)+'\n')


def manifest(e):
    p = Plan()
    n = e.get('n')
    if e['kind'] == 'listtree':
        values = [x for _, x in compare.random_input(e['seed'], n)]
        chunks = []
        for i in range(n):
            if not i or grid._hash(str(i+1)) >> 48 & ((1 << e['k'])-1) == 0:
                chunks.append([])
            chunks[-1].append(i)
        sort = e['mode'].startswith('sort-')
        leaves, owner = [], {}
        for chunk in chunks:
            v = p.var(*(values[i] for i in chunk))
            for i in chunk:
                owner[i] = v, chunk
            leaves.append(p.node('sort',v) if sort else v)
        p.fold(leaves, 'merge' if sort else 'join', e['mode'].endswith('list'))
        for i, x in e['edits']:
            values[i] = x
            v, chunk = owner[i]
            p.steps.append([(v, *(values[j] for j in chunk if values[j] != 'remove'))])
    elif e['kind'] == 'typecheck':
        assert e['shape'] == 'small'
        prev = p.var(0)
        rows, ids = [], []
        for i in range(n):
            ids.append(p.var(0,i))
            a = p.node('literal',ids[-1])
            prev = p.node('plus',a,prev)
            rows.extend([a,prev])
        p.fold(rows)
        for i,kind in e['edits']:
            p.steps.append([(ids[i],{'orig':0,'same':1,'new':2}[kind],i)])
    elif e['kind'] == 'rename':
        terms, targets = rename_ref.generate(e)
        rows, ids = [], []
        for i,t in enumerate(terms):
            ids.append(p.var(i+1, int(t=='F')))
            if '.' in t:
                a,b = map(int,t.split('.'))
                rows.append(p.node('use',ids[i],rows[a],rows[b]))
            else:
                rows.append(p.node('decl',ids[i]))
        p.fold(rows)
        for turn,i in enumerate(targets,1):
            p.steps.append([(ids[i],n+turn,int(terms[i]=='F'))])
    elif e['kind'] == 'scope':
        prev = p.var(0,0,0,0,0,0)
        ids, rows = [], []
        for tag in e['states'][0]:
            ids.append(p.var(int(tag)))
            prev = p.node('scope',ids[-1],prev)
            rows.append(p.node('take',prev))
        p.fold(rows)
        for old,new in zip(e['states'],e['states'][1:]):
            p.steps.append([(ids[i],int(b)) for i,(a,b) in enumerate(zip(old,new)) if a!=b])
    else:
        raise ValueError(e)
    return p,compare.expected(e)


def checkpoint(build):
    lines, answers = build()
    p, ids = Plan(), {}
    for line in lines:
        cmd,name,*args = line.split()
        if cmd == 'cell':
            if name in ids:
                p.steps.append([(ids[name],int(args[0]))])
            else:
                ids[name] = p.var(int(args[0]))
        elif cmd == 'task':
            op,*xs = args
            if op == 'end':
                idx = p.var(int(xs[0]))
            elif op in ('publish','observe','wrap','leaf'):
                idx = ids[xs[0]]
            elif op == 'first':
                idx = ids['hull']
            elif op == 'gate':
                idx = p.node('gate',ids['present'],p.var(int(xs[0])),ids[xs[1]],ids[xs[2]])
            elif op == 'range':
                idx = p.node('range',ids[xs[0]],p.var(*map(int,xs[1:])))
            else:
                assert op in ('merge','join')
                idx = p.node(op,*(ids[x] for x in xs))
            ids[name] = idx
        else:
            assert cmd == 'demand' and ids[name] == len(p.nodes)-1
    return p, answers


def cases():
    for e in json.loads((Path(compare.__file__).resolve().parents[1]/'experiments.json').read_text()):
        yield e['name'], *manifest(e)
    yield 'QuickHull', *checkpoint(check_settled.quick_hull)
    yield 'mergeSort-key', *checkpoint(check_settled.merge_sort)
