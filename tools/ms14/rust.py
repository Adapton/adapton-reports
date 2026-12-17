"""Pass consensus and two copies with impl/adapton-rs populated. Patch the second library first."""
import json, subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
cons,*roots=map(Path,sys.argv[1:])
assert len(roots)==2
variants=[]
for root in roots:
    cwd=root.resolve()/'drivers/rust'
    src=(cwd/'src/bin/listtree.rs').read_text()
    target=cwd/'src/bin/meter.rs'
    target.write_text(src.replace('let spans = take_spans();','snapshot(); let spans = take_spans();')+'\n'+(here/'alloc.rs').read_text())
    subprocess.run(['cargo','build','--release','--locked','--bin','listtree','--bin','meter'],cwd=cwd,check=True)
    variants.append(cwd/'target/release')
samples={}
for ex in json.loads((cons/'experiments.json').read_text()):
    if not ex['name'].startswith('mergesort-'):continue
    args=['bench',ex['mode'],str(ex['n']),str(ex['k']),str(ex['seed']),','.join(f'{i}:{v}' for i,v in ex['edits'])]
    records=samples[ex['name']]=[[],[]]
    for i in range(22):
        for j in ([0,1] if i%2==0 else [1,0]):
            meter=i>=17
            r=subprocess.run([variants[j]/('meter' if meter else 'listtree'),*args],text=True,capture_output=True,check=True)
            rows=list(map(json.loads,r.stdout.splitlines()))
            assert len(rows)==25
            if i==0:continue
            if meter:
                mem=[list(map(int,l.split())) for l in r.stderr.splitlines()]
                assert len(mem)==25 and all(len(x)==4 for x in mem)
                records[j].append(mem)
            else:
                records[j].append([[row.get(a+'_us',0) for a in ['inputTree','outputTree','edit','repair']] for row in rows])
    print(ex['name'],[s[-1][-1] for s in records])
(here/'raw/rust.json').write_text(json.dumps(samples)+'\n')
