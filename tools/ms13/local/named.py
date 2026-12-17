"""Compare two sort-tree and sort-list implementations on v6 edit traces."""
import hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
cons, base, opt = [Path(x).resolve() for x in sys.argv[2:]]
key = sys.argv[1]
sys.path.insert(0,str(cons/'tools'))
import compare
compare.IMPLS = ('fumola' if key=='fumola' else 'rust',)
port = compare.IMPLS[0]
manifest = cons/'experiments.json'

def run(ex, target, d, log):
    name = ex['name']
    history = d/(port+'.json')
    if key=='rs':
        args = [ex['mode'],ex['n'],ex['k'],ex['seed'],','.join(f'{i}:{v}' for i,v in ex['edits'])]
        cmd = [target,'history',name,*args,history] if log else [target,'bench',*args]
        text = subprocess.check_output(list(map(str,cmd)),text=True)
        if not log:
            rows = [json.loads(line) for line in text.splitlines()]
            return [sum(v for k,v in r.items() if k.endswith('_us') and k!='native_sort_us') for r in rows]
    else:
        src = subprocess.check_output([sys.executable,cons/'drivers/fumola/gen.py',manifest,name],text=True)
        env = dict(os.environ,FUMOLA_PERF='0' if log else '1')
        if not log:
            src = src.split('let h = A.peekHistory()')[0]+'() }'
            src = re.sub(r'let _ = (A.timeEnd\("[a-zA-Z]+"\));',r'prim "print" ("US " # debug_show (\1));',src)
        files = sorted(str(p.relative_to(target)) for p in (target/'fumola').rglob('*.fumola'))
        text = subprocess.check_output(['target/release/fumola-eval','eval',src,'-i',*files],cwd=target,env=env,text=True)
        if not log:
            times = [int(t) for t in re.findall(r'^US ([0-9_]+)',text,re.M)]
            assert len(times)==50, text[:80]
            return [a+b for a,b in zip(times[::2],times[1::2])]
        text, raw = text.split('HISTORY ',1)
        history.write_text(raw[:raw.rfind('\n}')+2])
    (d/(port+'.out')).write_text(text)
    ok,report,summary = compare.against_standard(ex,d,cons/'standard')
    assert ok and summary[port]=='agrees',report[:300]
    if key=="rs":
        # Rust Debug prints native function addresses. Preserve the alias pattern.
        ids = {}
        text = re.sub(r"0x[0-9a-f]{10,16}",lambda m: ids.setdefault(m[0],"ptr"+str(len(ids))),history.read_text())
        history.write_text(text)
    return compare.outputs(d/(port+'.out')),compare.load_history(history)

results = []
for ex in json.loads(manifest.read_text()):
    if not ex['name'].startswith('mergesort-'): continue
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        samples = [[],[]]
        for i in range(6):
            for j in ([0,1] if i%2==0 else [1,0]):
                times = run(ex,[base,opt][j],d,False)
                assert len(times)==25 and sum(times)>0
                if i: samples[j].append(times)
        print(key,ex['name'],[median(map(sum,s)) for s in samples],flush=True)
        a,h = run(ex,base,d,True)
        b,g = run(ex,opt,d,True)
        assert a==b and len(a)==25 and h==g
        digest = lambda x: hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        results.append(dict(name=ex['name'],us=samples,counts=[len(h[k]) for k in ('events','nodes','edges')],digests=[digest(h),digest(g)]))
        print('matched',results[-1]['counts'],flush=True)
(here/'raw'/f'{key}.json').write_text(json.dumps(results)+'\n')
