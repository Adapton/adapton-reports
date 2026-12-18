"""python3 maintenance.py /path/to/hazel/src/adapton_ml > maintenance.csv"""
from pathlib import Path
from subprocess import check_call, check_output
import tempfile,sys,shutil,os
here=Path(__file__).parent
def build(root,src):
    (root/'src').mkdir()
    (root/'dune-project').write_text('(lang dune 3.0)')
    (root/'src/dune').write_text('(library (name adapton))')
    (root/'dune').write_text('(executable (name maintain) (libraries adapton))')
    for f in ('maintain.ml','radix.ml'):
        shutil.copy(here/f,root/f)
    for f in src.glob('*.ml'):
        shutil.copy(f,root/'src'/f.name)
    for mode in ['full','root']:
        if mode=='root':
            f=root/'src/hash_trie.ml'
            s=f.read_text()
            assert s.count('Branch (n + d,')==2 and s.count('Branch (nl + nr,')==1
            s=s.replace('Branch (n + d,','Branch ((if path="/" then n+d else 0),')
            s=s.replace('Branch (nl + nr,','Branch ((if path="/" then nl+nr else 0),')
            f.write_text(s)
        check_call(['dune','build','maintain.exe','--profile','release'],cwd=root)
        shutil.copy(root/'_build/default/maintain.exe',root/mode)
def cases():
    return [('full',8),('root',8),('full',12),('root',12),('byte',0),('radix',0)]
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        build(root,Path(sys.argv[1]))
        if '--test' in sys.argv:
            for m,d in [('full',3),('root',0),('root',1),('root',3),('byte',0),('radix',0)]:
                for mode in ('0','1'):
                    check_call([root/('root' if m=='root' else 'full'),m,'test',str(d)],
                               env=dict(os.environ,ADAPTON_HISTORY=mode))
                    print('passed',m,d,mode,flush=True)
            sys.exit()
        print('trial,method,shape,depth,end,steps,checks,gets,puts,bytes,cpu_ms',flush=True)
        for trial in range(4):
            for shape in (['suffix'] if '--suffix' in sys.argv else ['spread','prefix','shadow','chain']):
                order=cases()
                if trial%2:order.reverse()
                if trial>=2:order=order[3:]+order[:3]
                for m,d in order:
                    cmd=[root/('root' if m=='root' else 'full'),m,shape,str(d)]
                    for line in check_output(cmd).decode().splitlines():
                        print(trial,line,sep=',',flush=True)
