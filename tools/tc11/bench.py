"""Timed values in nanoseconds. Frozen input versions, private writes per chunk."""
import json, sys
from bisect import bisect_right
from time import perf_counter_ns as clock
from adapton.engine import Engine

def check(e, lookup):
    if isinstance(e, int):
        return 0,0
    if isinstance(e, float):
        return 1,0
    if isinstance(e, str):
        t = lookup(e)
        return (3,1) if t is None else (t,0)
    op,a,b,*rest = e
    t,x = check(a,lookup)
    u,y = check(b,lookup)
    if op=='if':
        v,z = check(rest[0],lookup)
        return (v if u==3 else u), x+y+z+(t<2)+(u!=v and 3 not in (u,v))
    return int(op=='>'), x+y+(t in (1,2))+(u in (1,2))

def fresh():
    env, out = {}, []
    for name,e in defs:
        t,errors = check(e,env.get)
        env[name] = t
        out.append(t*100+errors)
    return out

def chunk(start, items, before):
    root = g.get(before) if before else None
    cache, pending, out = {}, {}, []
    def read(node):
        if node is not None and node not in cache:
            cache[node] = g.get(node)
        return cache.get(node)
    def lookup(x):
        if x in pending:
            return pending[x]
        node = root
        for bit in range(depth):
            if not node:
                return None
            node = read(node)[hashes[x]>>bit & 1]
        return read(node).get(x) if node else None
    def flush(path,node,changes):
        if not changes:
            return node
        old = read(node)
        if len(path)==depth:
            value = (old or {}) | changes
        else:
            parts = [{},{}]
            for x,t in changes.items():
                parts[hashes[x]>>len(path) & 1][x] = t
            value = tuple(flush(path+str(b),old[b] if old else None,parts[b]) for b in (0,1))
        return g.cell(f'node/{start}/{path}',value)
    for name,e in items:
        t,errors = check(e,lookup)
        pending[name] = t
        out.append(t*100+errors)
    return g.cell(f'root/{start}',flush('',root,pending)),g.cell(f'out/{start}',out)

def install(i):
    a,b = cuts[i:i+2]
    handles[i] = g.thunk(f'step/{a}',chunk,a,defs[a:b],roots[i-1] if i else None)

spec = json.load(sys.stdin)
defs, hashes, depth = spec['defs'],spec['hashes'],spec['d']
samples = []
for edit in [None]+spec['edits']:
    start = clock()
    if edit is None:
        g = Engine()
        cuts = [j for j,l in enumerate(spec['levels']) if j==0 or l>=spec['k']]+[len(defs)]
        handles,roots,outputs = [[None]*(len(cuts)-1) for _ in range(3)]
    else:
        j,defs_j = edit
        defs[j] = defs_j
        install(bisect_right(cuts,j)-1)
    for i in range(len(handles)):
        if edit is None:
            install(i)
        roots[i],outputs[i] = g.force(handles[i])
    built = clock()
    result = [v for c in outputs for v in g.get(c)]
    emitted = clock()
    expected = fresh()
    done = clock()
    assert result==expected
    samples.append([built-start,emitted-built,done-emitted])
print(json.dumps(samples))
