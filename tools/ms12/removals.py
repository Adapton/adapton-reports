"""Run the native Report 092 demand harnesses, saving timings before aggregation."""
import json
import os
import random
import subprocess
import sys
from pathlib import Path

LEVELS = {
    'rs': {50000: [10,12], 100000: [12,14], 500000: [12,16], 1000000: [12,16]},
    'fumola': {50000: [8,12], 100000: [8,12]},
}
DEMANDS = ['one','frac:0.02','frac:0.1','frac:0.25','frac:0.5','all']
ROUNDS = 3
COUNT = 8


def run(key, root, n, k, demand, rnd):
    if key == 'rs':
        positions = sorted(random.Random(7).sample(range(1,n), COUNT))
        cmd = ['target/release/report92','demand',n,k,demand,8,rnd,
               'at:' + ','.join(map(str,positions))]
        row = json.loads(subprocess.check_output(list(map(str,cmd)), cwd=root, text=True))
    else:
        env = dict(os.environ, RUST_MIN_STACK='1073741824', FUMOLA_PERF='1',
                   SHAPE='balanced', CMP='nat', STICKY_ABOVE='8', FRAC=demand,
                   SWEEP_GEN='cmp-sweep.py', ROUNDS='1', COUNT=str(COUNT))
        cmd = [sys.executable,'tools/report87-data.py',str(root/'target/release/fumola-mixed'),f'{n}:{k}@compiled']
        lines = subprocess.check_output(cmd, cwd=root, env=env, text=True).splitlines()
        row, = [json.loads(s) for s in lines if s.startswith('{"n"')]
        row['round'] = rnd
    if not row['ok'] or row['wrong'] or row['exit'] or len(row['stream_us']) != COUNT+1:
        raise ValueError(row)
    assert (row['n'],row['K'],row['frac']) == (n,k,demand)
    return row


if __name__ == '__main__':
    key, repo, dest, *sizes = sys.argv[1:]
    with Path(dest).open('w') as output:
        for n, levels in LEVELS[key].items():
            if sizes and str(n) not in sizes:
                continue
            for k in levels:
                for rnd in range(ROUNDS):
                    shift = 2*rnd
                    for demand in DEMANDS[shift:] + DEMANDS[:shift]:
                        row = run(key, Path(repo).resolve(), n,k,demand,rnd)
                        print(json.dumps(row,separators=(',',':')), file=output, flush=True)
