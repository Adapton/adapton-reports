"""python3 wide.py /path/to/hazel/src/adapton_ml > wide.csv"""
from pathlib import Path
from subprocess import check_call, check_output
import os,sys,tempfile,shutil
here=Path(__file__).parent
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/'src').mkdir()
    (root/'dune-project').write_text('(lang dune 3.0)')
    (root/'src/dune').write_text('(library (name adapton))')
    (root/'dune').write_text('(executable (name maintain) (libraries adapton))')
    for f in Path(sys.argv[1]).glob('*.ml'):
        shutil.copy(f,root/'src'/f.name)
    shutil.copy(here/'wide.ml',root)
    text=(here/'maintain.ml').read_text().split('module RH=')[0]
    text=text.replace('let n=5000','let n=Wide.n').replace('    L.make','    Wide.plan program;\n    L.make')
    text=text.replace('[1;10;25;50;100]','[10]')
    text+="""
module W=Run(Wide)
let () = if Sys.argv.(2)="test" then W.test Wide.depth else W.benchmark Sys.argv.(2) Wide.depth
"""
    (root/'maintain.ml').write_text(text)
    check_call(['dune','build','maintain.exe','--profile','release'],cwd=root)
    exe=root/'_build/default/maintain.exe'
    policies=['1','2','3','4','6','8','global','local']
    for w in policies:
        for history in ['0','1']:
            check_call([exe,w,'test','0','100'],env=dict(os.environ,ADAPTON_HISTORY=history))
    print('trial,n,policy,shape,depth,end,steps,checks,gets,puts,bytes,cpu_ms',flush=True)
    for trial in range(4):
        order=policies if trial%2==0 else policies[::-1]
        if trial>=2:order=order[4:]+order[:4]
        for n in [100,1000,5000]:
            for shape in ['spread','chain']:
                for w in order:
                    for line in check_output([exe,w,shape,'0',str(n)]).decode().splitlines():
                        print(trial,n,line,sep=',',flush=True)
