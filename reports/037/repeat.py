"""Run beside unpacked scope-binary, one Node process per sample."""
from pathlib import Path
from subprocess import run
arms=['fresh','general','standing-general','bespoke','standing-bespoke']
for t in range(3):
    p=Path(f'trial{t}')
    p.mkdir(exist_ok=True)
    with (p/'scope.log').open('w') as f:
        for n in [10000,50000,100000]:
            for w in [1,8]:
                for j,seed in enumerate([17,42,73]):
                    o=(3*t+j)%5
                    for a in arms[o:]+arms[:o]:
                        print('BEGIN',seed,a,file=f,flush=True)
                        run(['node','--require','./idb_stub.js','./haz3ltest.bc.js','check',str(n),'9',str(seed),a,str(w)],stdout=f,check=True)
