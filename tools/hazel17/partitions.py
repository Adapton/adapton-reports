"""python3 partitions.py /path/to/hazel/src/adapton_ml > partitions.csv"""
import os,sys,shutil,tempfile
from pathlib import Path
from subprocess import check_call,check_output
from maintenance import build
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    build(root,Path(sys.argv[1])) # leaves the root-count variant in src
    shutil.copy(Path(__file__).with_name('partitions.ml'),root)
    (root/'dune').write_text('(executable (name partitions) (modules partitions) (libraries adapton))')
    check_call(['dune','build','partitions.exe','--profile','release'],cwd=root)
    exe=root/'_build/default/partitions.exe'
    bits=['0','2','4','6','8','10','12','-1']
    for p in bits:
        for mode in ['0','1']:
            check_call([exe,p,'test'],env=dict(os.environ,ADAPTON_HISTORY=mode))
    print('trial,shape,bits,setup,initial_bytes,ms,bytes,steps,checks,redirects,gets,puts',flush=True)
    for t in range(4):
        order=bits if t%2==0 else bits[::-1]
        if t>=2:order=order[4:]+order[:4]
        for shape in ['spread','dense','fan']:
            for p in order:
                print(t,check_output([exe,p,shape]).decode().strip(),sep=',',flush=True)
