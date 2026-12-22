"""Scaled fixed plans for 030. See SCALE.md for the demand contract."""
import json, random, subprocess, sys, tempfile
from pathlib import Path
from plans import Plan, manifest, compare

EDITS = 120


def slots(n, count):
    return random.Random(30).sample(range(n), count)


def scopes(n, source):
    block, rows = manifest(source)
    p, roots = Plan(), []
    for i in range(n):
        offset = len(p.nodes)
        for op, *args in block.nodes:
            p.node(op, *(args if op == 'var' else [offset+j for j in args]))
        roots.append(len(p.nodes)-1)
    p.fold(roots)
    current = [rows[0]]*n
    answers = [rows[0]*n]
    for t in range(EDITS):
        b, j = divmod(t, len(rows)-1)
        i = slots(n, n)[b % n]
        p.steps.append([(i*len(block.nodes)+v, x) for v,x in block.steps[j+1]])
        current[i] = rows[j+1]
        answers.append([x for row in current for x in row])
    return p, answers


def hull(n):
    p = Plan()
    flags = [p.var(1) for _ in range(n//2)]
    gates = [p.node('gate', flag, p.var(2*i), p.var(2*i), p.var(2*i+1))
             for i,flag in enumerate(flags)]
    p.node('join', p.fold(gates), p.var(n))
    ids = list(range(n+1))
    answers = [ids]
    for i in slots(n//2, EDITS//2):
        p.steps.extend([[(flags[i],0)], [(flags[i],1)]])
        answers.extend([ids[:2*i+1]+ids[2*i+2:], ids])
    return p, answers


def keys(n):
    p = Plan()
    rng = random.Random(10)
    values = [rng.randrange(64)*n+i for i in range(n)]
    ids = [p.var(x) for x in values]
    root = p.fold(ids,'merge')
    p.fold([p.node('range', root, p.var(i*n,(i+16)*n)) for i in range(0,64,16)])
    answers = [sorted(values)]
    for i in slots(n, EDITS//2):
        for x in ((values[i]+32*n)%(64*n), values[i]):
            values[i] = x
            p.steps.append([(ids[i],x)])
            answers.append(sorted(values))
    return p, answers


def chain(n):
    edits = [(i,x) for i in slots(n,EDITS//3) for x in ('same','new','orig')]
    return 'typecheck',n*2,0,*manifest(dict(kind='typecheck',shape='small',n=n,edits=edits))


def cases():
    src = json.loads((Path(compare.__file__).resolve().parents[1]/'experiments.json').read_text())
    for level in range(3):
        for e in src:
            kind, name = e['kind'], e['name']
            if kind == 'listtree':
                n = [1024,4096,8192][level]
                edits = [(i,'remove' if t%2==0 else 753+t) for t,i in enumerate(slots(n,EDITS))]
                for k in ([6,4,8] if level==1 else [6]):
                    yield name,n,k,*manifest(dict(e,n=n,k=k,edits=edits))
            elif kind == 'typecheck':
                n = 64*4**level
                yield chain(n)
            elif kind == 'rename':
                n = 128*4**level
                yield 'rename-'+str(e['seed']),n,0,*manifest(dict(e,n=n,renames=EDITS))
            else:
                assert kind == 'scope'
                n = 16*4**level
                yield name,n*6,0,*scopes(n,e)
        n = 256*4**level
        yield 'QuickHull',n+1,0,*hull(n)
        yield 'mergeSort-key',n,0,*keys(n)


def validate(p):
    depths = []
    for op,*args in p.nodes:
        if op != 'var':
            assert all(0 <= i < len(depths) for i in args)
        depths.append(0 if op=='var' else 1+max(depths[i] for i in args))
    assert len(p.steps)==EDITS+1
    assert all(s and all(p.nodes[v][0]=='var' for v,*_ in s) for s in p.steps[1:])
    return max(depths)


def measure(cases):
    language, binary = sys.argv[1:3]
    methods = (['adapton','optimized','incremental','fresh'] if language=='ocaml'
               else ['adapton','salsa','fresh'])
    with tempfile.TemporaryDirectory() as d, open(language+'.jsonl','w') as output:
        path = Path(d)/'plan'
        for name,n,k,p,expected in cases():
            depth = validate(p)
            p.write(path)
            def run(m,mode):
                exe,engine = (sys.argv[3],'adapton') if m=='optimized' else (binary,m)
                return subprocess.check_output([exe,engine,path,mode],text=True).splitlines()
            for m in methods:
                for i,(line,answer) in enumerate(zip(run(m,'check'),expected,strict=True)):
                    if json.loads(line)!=answer:
                        raise ValueError((name,n,k,m,i))
            print('verified',name,n,k,depth,flush=True)
            data = {m:[] for m in methods}
            for r in range(12):
                j = r%len(methods)
                for m in methods[j:]+methods[:j]:
                    row = list(map(int,run(m,'time')))
                    assert len(row)==len(expected) and min(row)>=0
                    data[m].append(row)
            for m,rows in data.items():
                line = json.dumps([name,n,k,len(p.nodes),depth,m,rows],separators=(',',':'))
                print(line,file=output,flush=True)
                print('SCALE',line,flush=True)


if __name__ == '__main__':
    measure(cases)
