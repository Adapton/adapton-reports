"""python3 renames.py /path/to/hazel/src/adapton_ml > renames.csv"""
from pathlib import Path
from subprocess import check_call, check_output
import tempfile,sys
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/'src').mkdir()
    (root/'dune-project').write_text('(lang dune 3.0)')
    (root/'src/dune').write_text('(library (name adapton))')
    (root/'dune').write_text('(executable (name rename) (libraries adapton))')
    (root/'rename.ml').write_bytes(Path(__file__).with_name('rename.ml').read_bytes())
    for f in Path(sys.argv[1]).glob('*.ml'):
        (root/'src'/f.name).write_bytes(f.read_bytes())
    check_call(['dune','build','rename.exe','--profile','release'],cwd=root)
    def run(n,m,mode):
        return check_output([root/'_build/default/rename.exe',str(n),m,mode]).decode()
    methods=['direct','B1','B5']
    print('trial,n,method,mode,start,end,nodes,edges,bytes,cpu_ms')
    for n in [4,100]:
        for m in methods:
            print(run(n,m,'missing'),file=sys.stderr,end='')
        for trial in range(9):
            i=trial%3
            for mode in (['fresh','toggle'] if trial%2==0 else ['toggle','fresh']):
                for m in methods[i:]+methods[:i]:
                    for line in run(n,m,mode).splitlines():
                        print(trial,line,sep=',',flush=True)
