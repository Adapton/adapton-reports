"""python3 scale.py /path/to/hazel/src/adapton_ml > scale.csv
python3 scale.py /path/to/hazel/src/adapton_ml --spread > spread.csv"""
from pathlib import Path
from subprocess import check_call, check_output
import tempfile,sys
spread = "--spread" in sys.argv
stops = [0,1,10,25,50,100] if spread else [0,100,500,1000,5000,10000,25000,50000,75000,100000,125000,150000]
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/'src').mkdir()
    (root/'dune-project').write_text('(lang dune 3.0)')
    (root/'src/dune').write_text('(library (name adapton))')
    (root/'dune').write_text('(executables (names rename stable) (libraries adapton))')
    for name in ['rename.ml','stable.ml']:
        text=Path(__file__).with_name(name).read_text()
        old='(if n=4 then [0;100;1000;10000;50000;200000] else [0;100;1000;10000;50000])'
        assert text.count(old)==1
        if spread:
            text=text.replace('checks := 0;', 'checks := 0; A.reset_stats ();')
            text=text.replace('let retained = bytes () - base in','let retained = bytes () - base in let stats = A.stats () in')
            text=text.replace('%.6f', '%d,%d,%d,%.6f').replace('edges retained (elapsed', 'edges retained stats.gets stats.puts !checks (elapsed')
            # Skip the producer and its one consumer. Stride coprime to 4998.
            edit='rename (n-1) (' if name=='stable.ml' else 'L.replace lp (n-1) (n-1,x)'
            assert text.count(edit)==1
            site='let site = 2 + ((1877 * j) mod (n-2)) in '
            text=text.replace(edit,site+('rename site (' if name=='stable.ml' else 'L.replace lp site (site,x)'))
        (root/name).write_text(text.replace(old,'['+';'.join(map(str,stops))+']'))
    for f in Path(sys.argv[1]).glob('*.ml'):
        (root/'src'/f.name).write_bytes(f.read_bytes())
    check_call(['dune','build','rename.exe','stable.exe','--profile','release'],cwd=root)
    exe=root/'_build/default'
    print('trial,n,method,mode,start,end,nodes,edges,bytes,'+('gets,puts,checks,' if spread else '')+'cpu_ms',flush=True)
    methods=['direct','stable','B5','B1']
    for trial in range(4 if spread else 8):
        i=trial%4
        for mode in (['fresh'] if spread else ['fresh','toggle'] if trial%2==0 else ['toggle','fresh']):
            for m in methods[i:]+methods[:i]:
                cmd=[exe/'stable.exe','5000',mode] if m=='stable' else [exe/'rename.exe','5000',m,mode]
                for line in check_output(cmd).decode().splitlines():
                    print(trial,line,sep=',',flush=True)
