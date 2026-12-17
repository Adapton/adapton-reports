"""Run the unmodified Fumola library on the v6 named traces with each span reported."""
from pathlib import Path
import json,sys,subprocess,os,re
here=Path(__file__).parent
cons,root=map(lambda x:Path(x).resolve(),sys.argv[1:])
paths=sorted(str(p.relative_to(root)) for p in (root/'fumola').rglob('*.fumola'))
out={}
for name in ('mergesort-tree','mergesort-list'):
    src=subprocess.check_output([sys.executable,cons/'drivers/fumola/gen.py',cons/'experiments.json',name],text=True)
    src=src.split('let h = A.peekHistory()')[0]+'() }'
    src=re.sub(r'let _ = (A.timeEnd\("[a-zA-Z]+"\));',r'prim "print" ("US " # debug_show (\1));',src)
    rows=[]
    for i in range(6):
        r=subprocess.check_output(['target/release/fumola-eval','eval',src,'-i',*paths],cwd=root,env=dict(os.environ,FUMOLA_PERF='1'),text=True)
        row=[int(t) for t in re.findall(r'^US ([0-9_]+)',r,re.M)]
        assert len(row)==50 and min(row)>=0
        if i:rows.append(row)
    out[name]=rows
(here/'raw/fumola.json').write_text(json.dumps(out)+'\n')
