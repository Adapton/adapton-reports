"""Generate one identical AST and edit stream for the two native engine adapters."""
import itertools, json, os, random, subprocess, sys
from pathlib import Path
from adapton.experiments import _hash, level

here = Path(__file__).resolve().parent
n = 1024

def workload(shape):
    def name(prefix, i):
        return prefix + str(i if shape == 'large' else i % 4)
    defs = []
    for i in range(n//2):
        a = name('a',i)
        prev = name('b',i-1) if i else 0
        expr = ['+',a,prev]
        if shape == 'large':
            for j in range(6):
                term = ['if',['>',a,j],['-',['*',a,j+2],prev],['+',prev,j]]
                expr = ['+',expr,term] if j else term
        defs.extend([(a,i),(name('b',i),expr)])
    edits = []
    for j in range(30):
        i = ((j//3)*7919+17) % (n//2)
        x = defs[2*i][0]
        change = ('hidden',i) if shape=='scope' else (x,['+',i,1000])
        edits.append((2*i,[change,(x,1.5),(x,i)][j%3]))
    return dict(defs=defs, edits=edits, hashes={x:_hash(x)&511 for x,_ in defs+[('hidden',0)]},
                levels=[level('def-'+('ab'[j%2])+str(j//2))>>18 for j in range(n)])

if __name__ == '__main__':
    rng = random.Random(11)
    jobs = list(itertools.product(['large','shadow','scope'],[0,3,6],[0,3,6,9]))
    for trial in range(1,6):
        rng.shuffle(jobs)
        for shape,k,d in jobs:
            data = json.dumps(dict(workload(shape),k=k,d=d))
            cmd = [sys.executable,here/'bench.py'] if sys.argv[1]=='py' else ['node',here/'bench.mts']
            samples = json.loads(subprocess.check_output(cmd,input=data,text=True))
            assert len(samples)==31 and all(min(s)>0 for s in samples)
            for j, sample in enumerate(samples,-1):
                print(trial,shape,n,k,d,j,*sample,sep=',',flush=True)
