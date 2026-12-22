"""Run in reports/027/ports after its original build.py."""
from pathlib import Path
import hashlib,itertools,subprocess,json
here=Path(__file__).resolve().parent
src=Path('trial.rs').read_text()
assert hashlib.sha256(src.encode()).hexdigest()=='a4ca49cd6f985358cc14814ac8474c0cc03c55b4beaa8a69543b62df71e6961b'
i=src.index('    if t.inc {',src.index('fn scope(t:'))
Path('build/src/bin/paired.rs').write_text(src[:i]+(here/'run.rs').read_text()+src[i:]+(here/'peer.rs').read_text())
with open('build/Cargo.toml','a') as f:
    f.write('\n[dependencies.salsa]\nversion="=0.28.7"\n')
subprocess.run(['cargo','build','--release','--bin','paired'],cwd='build',check=True)
clients=['fresh','bespoke','general','peer']
for n,w in itertools.product([10000,50000],[1,8]):
    def run(mode,seed,c):
        test='scope-'+('general' if c=='general' else 'bespoke')+str(w)
        return subprocess.check_output(['build/target/release/paired',test,str(n),'9',str(seed),
                                        'inc' if c in clients[1:3] else c, mode])
    for seed,c in itertools.product([12345,12346,12347],clients):
        run('check',seed,c)
    for seed in [12345,12346,12347]:
        for i in range(4):
            for c in clients[i:]+clients[:i]:
                row=json.loads(run('time',seed,c))
                assert len(row)==129 and sorted(row)==row
                print('SCOPE',json.dumps(['rust',n,w,seed,i,c,row],separators=(',',':')),flush=True)
