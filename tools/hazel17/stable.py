"""python3 stable.py /path/to/hazel/src/adapton_ml > stable.csv"""
from pathlib import Path
from subprocess import check_call, check_output
import tempfile,sys,os
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/'src').mkdir()
    (root/'dune-project').write_text('(lang dune 3.0)')
    (root/'src/dune').write_text('(library (name adapton))')
    (root/'dune').write_text('(executables (names rename stable) (libraries adapton))')
    for name in ['rename.ml','stable.ml']:
        (root/name).write_bytes(Path(__file__).with_name(name).read_bytes())
    for f in Path(sys.argv[1]).glob('*.ml'):
        (root/'src'/f.name).write_bytes(f.read_bytes())
    check_call(['dune','build','rename.exe','stable.exe','--profile','release'],cwd=root)
    exe=root/'_build/default'
    for history in ('0','1'):
        check_call([exe/'stable.exe','test'],env=dict(os.environ,ADAPTON_HISTORY=history))
    print('trial,n,method,mode,start,end,nodes,edges,bytes,cpu_ms')
    for n in [4,100]:
        for trial in range(9):
            methods=['direct','stable','B5']
            i=trial%3
            for mode in (['fresh','toggle'] if trial%2==0 else ['toggle','fresh']):
                for m in methods[i:]+methods[:i]:
                    cmd=[exe/'stable.exe',str(n),mode] if m=='stable' else [exe/'rename.exe',str(n),m,mode]
                    for line in check_output(cmd).decode().splitlines():
                        print(trial,line,sep=',',flush=True)
