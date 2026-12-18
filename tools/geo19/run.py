"""python3 run.py /path/to/adapton-ml trace.csv > trials.csv"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import tempfile,sys,subprocess,shutil,os
here=Path(__file__).resolve().parent
methods=['scan','rebuild','direct','derived','reuse','trace']
def run(job):
    n,kind,k,m,t=job
    p=subprocess.run([binary,*map(str,job)],capture_output=True,text=True)
    if p.returncode: raise RuntimeError((job,p.stderr[:500]))
    assert len(p.stdout.splitlines())==33
    assert len(p.stderr.splitlines())==33 and all(len(r.split())==k for r in p.stderr.splitlines())
    return p.stdout,p.stderr

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/'src').mkdir()
    for f in (Path(sys.argv[1])/'src').glob('*.ml'): shutil.copy(f,root/'src')
    shutil.copy(here/'bench.ml',root)
    (root/'dune-project').write_text('(lang dune 3.0)\n')
    (root/'src/dune').write_text('(library (name adapton))\n')
    (root/'dune').write_text('(executable (name bench) (libraries adapton))\n')
    subprocess.run(['dune','build','--profile','release','bench.exe'],cwd=root,check=True)
    if 'AUDIT' in os.environ:
        tests=root/'tests'
        tests.mkdir()
        prefix=(here/'bench.ml').read_text().split('(* @edit *)')[0]
        (tests/'check.ml').write_text(prefix+(here/'check.ml').read_text())
        (tests/'dune').write_text('(executable (name check) (libraries adapton))\n')
        subprocess.run(['dune','exec','--profile','release','./tests/check.exe'],cwd=root,check=True)
    binary=root/'_build/default/bench.exe'
    trace = Path(sys.argv[2]).open('w')
    print('n,edit,k,method,trial,t,ms,chunks,insertions,merges,gets,repairs',file=trace,flush=True)
    print('n,edit,k,method,trial,t,ms,blocks,old,new,writes,gets,repairs,qreads,reuses',flush=True)
    sizes=[10000] if 'AUDIT' in os.environ else [1000000,100000,50000,10000]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for n in sizes:
            for kind in (['hot'] if 'HOT' in os.environ else ['insert','remove','replace','swap']):
                for k in [8,64]:
                    jobs=[(n,kind,k,methods[(j+2*t)%6],t) for t in range(3) for j in range(6)]
                    rows=list(pool.map(run,jobs))
                    assert len({ids for _,ids in rows})==1,(n,kind,k)
                    if kind=='hot':
                        ids=rows[0][1].splitlines()
                        assert all(a!=b for a,b in zip(ids,ids[1:]))
                    for job,(r,_) in zip(jobs,rows):
                        print(r,end='',file=trace if job[3]=='trace' else sys.stdout,flush=True)
                    print(n,kind,k,file=sys.stderr,flush=True)
