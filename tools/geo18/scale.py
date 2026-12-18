"""Run with python3 scale.py /absolute/path/to/adapton-ml > scale.csv."""
import concurrent.futures as futures
from pathlib import Path
import tempfile, subprocess, shutil, sys, os
here=Path(__file__).resolve().parent
sizes=[1000000,100000,50000,10000]
prefixes=[8,1,32,128]
methods=['scan','plainCursor','setOnly','plainSet','cursor']
def trial(job):
    n,k,m,t=job
    stem=logs/f'{n}-{k}-{m}-{t}'
    ids=stem.with_suffix('.ids')
    times=stem.with_suffix('.csv')
    with times.open('w') as out:
        subprocess.run([exe,'scale',str(n),str(k),m,str(t),ids],stdout=out,check=True)
    assert len(times.read_text().splitlines())==7
    print(stem.name,file=sys.stderr,flush=True)
    return times,ids

def measure():
    print('n,pattern,query,trial,method,edits,ms,gets')
    with futures.ThreadPoolExecutor(max_workers=int(os.getenv('SCALE_WORKERS','5'))) as pool:
        for k in prefixes:
            jobs=[(n,k,methods[(i+2*t)%5],t) for t in range(3) for n in sizes for i in range(5)]
            refs={}
            for (n,_,m,t),(times,ids) in zip(jobs,pool.map(trial,jobs)):
                if t==0 and m=='scan':
                    refs[n]=ids.read_bytes()
                    assert refs[n].count(b'\n')==1025
                assert ids.read_bytes()==refs[n],ids.name
                print(times.read_text(),end='',flush=True)

def measure_updates():
    print('n,trace,trial,method,moves,visits,ms,bytes')
    jobs=[(n,trace,t,(j+t)%4) for n in sizes for t in range(3)
          for trace in ['mixed','same','cross'] for j in range(4)]
    def update(job):
        return subprocess.check_output([exe,'write',*map(str,job)],text=True)
    with futures.ThreadPoolExecutor(max_workers=2) as pool:
        for row in pool.map(update,jobs):
            print(row,end='',flush=True)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        (root/'src').mkdir()
        for p in (Path(sys.argv[1])/'src').glob('*.ml'):shutil.copy(p,root/'src')
        for p in ['bench.ml','geo.ml']:shutil.copy(here/p,root)
        (root/'dune-project').write_text('(lang dune 3.0)\n')
        (root/'src/dune').write_text('(library (name adapton))\n')
        (root/'dune').write_text('(executable (name bench) (libraries adapton))\n')
        subprocess.run(['dune','build','--profile','release','bench.exe'],cwd=root,check=True)
        exe=root/'_build/default/bench.exe'
        logs=root
        if sys.argv[2:]==["updates"]:measure_updates()
        else:measure()
