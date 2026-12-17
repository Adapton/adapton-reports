"""Compare the two benchmark revisions inside each language with logging on."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REVS = {
    'py': ('dae9a42412ae7fd34e82cc60607fc8facf8864d0', '095eafc19dac007310a82b543c1c54fb09822998'),
    'ts': ('3857e0c9b06959f5050e0d40e6ee8dfe427eafaa', '88d0215333c860579447d35539a8bbd2d14a0015'),
}
STREAMS = ['events', 'nodes', 'edges']


def programs(k, repo):
    before, after = REVS[k]
    tree = 'adapton' if k == 'py' else 'src'
    subprocess.run(['git','diff','--exit-code',before,after,'--',tree],cwd=repo,check=True)
    subprocess.run(['git','diff','--exit-code',after,'--',tree],cwd=repo,check=True)
    path = 'bench/main.py' if k == 'py' else 'bench/main.mjs'
    return [subprocess.check_output(['git','show',f'{rev}:{path}'],cwd=repo,text=True)
            for rev in (before,after)]


def python_driver(src):
    from adapton import Engine
    # Stabilize only the engine address embedded in the thunk argument repr.
    class Logged(Engine):
        def __repr__(self):
            return '<Engine>'

    ns = {}
    code = src.split('for line in sys.stdin:')[0]
    assert code.count('g = Engine()') == 1
    code = code.replace('g = Engine()', 'g = Logged(history=True)')
    code = code.replace('return rows','return rows, g.history()',1)
    exec(code, ns)
    ns['Logged'] = Logged
    return ns['incremental']


def python_runs(sources):
    before, after = map(python_driver,sources)
    for n in (4096,8192,16384,32768):
        for seed in range(11,16):
            state, data = seed, []
            for _ in range(n):
                state = state * 48271 % 2147483647
                data.append(state)
            blocks = [data[j:j+256] for j in range(0,n,256)]
            edits = []
            for i in range(16):
                p = (11+37*i)%len(blocks)
                edits.append((p,[-i-1]+blocks[p][1:]))
            for cap in (256,n//10,n):
                rows,h = before(blocks,edits,cap)
                other,changed = after(blocks,edits,cap)
                assert rows == other and len(rows)==17
                assert all(h[s] and h[s]==changed[s] for s in STREAMS)
                assert {e['edge']['status'] for e in h['edges']} == {'aligned','signaled'}
                digest = lambda x: hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
                yield ['py',n,seed,cap,len(rows),*[len(h[s]) for s in STREAMS],digest(h),digest(changed)]


def main(py,ts):
    if not __debug__:
        raise RuntimeError('run without -O')
    sys.path.insert(0,str(py))
    js = subprocess.Popen(['node',HERE/'history.mjs',ts],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    js.stdin.write(json.dumps(programs('ts',ts)))
    js.stdin.close()
    rows = list(python_runs(programs('py',py)))
    rows.extend(json.loads(line) for line in js.stdout)
    assert js.wait()==0 and len(rows)==120
    assert len({tuple(r[:4]) for r in rows})==120 and all(r[-1]==r[-2] for r in rows)
    with (HERE/'raw/history.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['port','size','seed','cap','outputs','events','nodes','edges','before_sha256','after_sha256'])
        w.writerows(rows)


if __name__ == '__main__':
    main(*(Path(x).resolve() for x in sys.argv[1:]))
